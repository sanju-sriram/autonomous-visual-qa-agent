import asyncio
import base64
import json
import os
from openai import OpenAI
from playwright.async_api import async_playwright

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY"))

def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

async def get_page_state(page, screenshot_path="state.png"):
    await page.screenshot(path=screenshot_path, full_page=False)
    
    dom_tree = await page.evaluate("""
        () => {
            const elements = [];
            const nodes = document.querySelectorAll('button, a, input, select, textarea, [role="button"]');
            nodes.forEach((node, index) => {
                const rect = node.getBoundingClientRect();
                if (rect.width > 0 && rect.height > 0) {
                    elements.push({
                        element_id: index,
                        tag: node.tagName.toLowerCase(),
                        text: node.innerText || node.value || node.getAttribute('placeholder') || '',
                        id_attr: node.id || null,
                        class_attr: node.className || null
                    });
                }
            });
            return elements;
        }
    """)
    return screenshot_path, dom_tree

def ask_vision_agent(goal: str, screenshot_path: str, dom_tree: list, previous_error: str = None):
    base64_img = encode_image(screenshot_path)
    
    system_prompt = (
        "You are an expert E2E Quality Assurance Agent. Look at the webpage screenshot "
        "and DOM elements to complete the goal. Reply ONLY in valid JSON format."
    )
    
    user_content = [
        {"type": "text", "text": f"User Goal: {goal}\nInteractive DOM Elements: {json.dumps(dom_tree)}"},
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_img}"}}
    ]
    
    if previous_error:
        user_content.append({"type": "text", "text": f"PREVIOUS STEP FAILED WITH ERROR: {previous_error}. Self-heal and select an alternative selector."})
        
    user_content.append({"type": "text", "text": (
        "Return JSON in this format:\n"
        "{\n"
        '  "action": "click" | "type" | "complete",\n'
        '  "selector": "CSS selector or text",\n'
        '  "value": "text to type if action is type",\n'
        '  "reasoning": "explanation of visual decision"\n'
        "}"
    )})

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        temperature=0.1,
        response_format={"type": "json_object"}
    )
    
    return json.loads(response.choices[0].message.content)

async def run_agent_workflow(target_url: str, goal: str, max_steps: int = 5):
    logs = []
    generated_code_steps = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 720})
        
        logs.append(f"🌐 Navigating to {target_url}")
        await page.goto(target_url, wait_until="networkidle")
        
        generated_code_steps.append(f"    page.goto('{target_url}')")
        
        step = 0
        last_error = None
        
        while step < max_steps:
            step += 1
            screenshot_path, dom_tree = await get_page_state(page)
            
            action_plan = ask_vision_agent(goal, screenshot_path, dom_tree, previous_error=last_error)
            logs.append(f"🤖 Step {step} Decision: {action_plan['reasoning']}")
            
            action = action_plan.get("action")
            selector = action_plan.get("selector")
            value = action_plan.get("value", "")
            
            if action == "complete":
                logs.append("✅ Goal successfully achieved!")
                break
                
            try:
                if action == "click":
                    logs.append(f"⚡ Executing Click on: `{selector}`")
                    await page.click(selector, timeout=5000)
                    generated_code_steps.append(f"    page.click('{selector}')")
                elif action == "type":
                    logs.append(f"⌨️ Typing '{value}' into `{selector}`")
                    await page.fill(selector, value, timeout=5000)
                    generated_code_steps.append(f"    page.fill('{selector}', '{value}')")
                
                last_error = None
                await page.wait_for_timeout(2000)
                
            except Exception as e:
                last_error = str(e)
                logs.append(f"⚠️ Action failed! Self-healing triggered. Error: {last_error[:100]}")
                step -= 1
                
        await browser.close()
        
    python_script = "import pytest\nfrom playwright.sync_api import Page\n\ndef test_agent_generated_workflow(page: Page):\n"
    python_script += "\n".join(generated_code_steps) + "\n"
    
    return logs, python_script