import requests
import json
import gradio as gr     # A library used for front-end

## BACKEND
url = "http://localhost:11434/api/generate"

headers = {
    'Content-Type': 'application/json'
}

chat_history = []

def generate_response(prompt):
    chat_history.append(prompt)
    final_prompt = "\n".join(chat_history)

    # request
    data = {
        "model": "codeguru",
        "prompt": final_prompt,
        "stream": False
    }
    # response
    response = requests.post(url=url, headers=headers, data=json.dumps(data))
    # success
    if response.status_code == 200:
        response = response.text
        data = json.loads(response)
        final_response = data['response']
        return final_response
    else:
        print('An error occurred:', response.text)

## FRONTEND
interface = gr.Interface(
    fn=generate_response,
    inputs=gr.Textbox(lines=4, placeholder="Enter your prompt"),
    outputs="text"
)

interface.launch()