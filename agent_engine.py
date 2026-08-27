import base64
import json
import ollama

class VisionTestAgent:
    def __init__(self, model_name="llava"):
        self.model_name = model_name

    def decide_next_action(self, image_bytes, elements_data, user_goal, history):
        encoded_image = base64.b64encode(image_bytes).decode('utf-8')

        system_prompt = f"""
        You are an autonomous web testing agent.
        USER GOAL: "{user_goal}"
        
        PAST ACTIONS: {json.dumps(history)}
        INTERACTIVE ELEMENTS ON SCREEN:
        {json.dumps(elements_data, indent=2)}
        
        Analyze the screenshot and available elements. Return ONLY a valid JSON object matching this structure:
        {{
            "thought": "Reasoning about current page state vs goal",
            "action": "click" | "type" | "finish" | "fail",
            "target_id": <int element id from data-ai-id>,
            "text_to_type": "<string if action is type, else empty>"
        }}
        """

        response = ollama.chat(
            model=self.model_name,
            messages=[{
                'role': 'user',
                'content': system_prompt,
                'images': [encoded_image]
            }]
        )
        
        try:
            return json.loads(response['message']['content'])
        except Exception:
            content = response['message']['content']
            json_str = content[content.find('{'):content.rfind('}')+1]
            return json.loads(json_str)

    def generate_pytest_script(self, target_url, action_history):
        script = f"""import pytest
from playwright.sync_api import Page, expect

def test_autonomous_generated_flow(page: Page):
    # Step 1: Navigate to target URL
    page.goto("{target_url}")
    page.wait_for_load_state("networkidle")
    
"""
        for i, step in enumerate(action_history, 1):
            action = step['action']
            target = step.get('target_text', 'element')
            
            if action == 'click':
                script += f'    # Step {i}: Click {target}\n'
                script += f'    page.get_by_text("{target}").first.click()\n\n'
            elif action == 'type':
                text = step.get('text_to_type', '')
                script += f'    # Step {i}: Type into {target}\n'
                script += f'    page.get_by_text("{target}").first.fill("{text}")\n\n'
                
        script += '    # Final Assertion\n    expect(page).not_to_have_url("about:blank")\n'
        return script
