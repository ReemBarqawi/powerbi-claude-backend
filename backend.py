from flask import Flask, request, jsonify
from flask_cors import CORS
from anthropic import Anthropic
from dotenv import load_dotenv
import json
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

client = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY")
)


@app.route("/")
def home():
    return "Power BI Claude Backend Running"


@app.route('/api/query', methods=['POST'])
def query():
    try:
        data = request.json
        user_query = data.get('query')
        semantic_model = data.get('semanticModel')

        system_prompt = f"""You are a Power BI and data visualization expert.

You have access to this data model:

{json.dumps(semantic_model, indent=2)}

The user will ask a question about their data.

Generate a valid Vega-Lite visualization specification.

Always respond ONLY with valid JSON:

{{
  "understood_intent": "What the user is asking for",
  "spec": {{}},
  "explanation": "Why this visualization answers the question"
}}

No markdown. No extra text.
"""

        response = client.messages.create(
            model='claude-3-5-sonnet-20241022',
            max_tokens=2000,
            system=system_prompt,
            messages=[
                {
                    'role': 'user',
                    'content': f'User query: {user_query}'
                }
            ]
        )

        response_text = response.content[0].text
        result = json.loads(response_text)

        return jsonify(result)

    except json.JSONDecodeError:
        return jsonify({
            'error': 'Claude response was not valid JSON',
            'response': response_text
        }), 400

    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500


if __name__ == '__main__':
    app.run(debug=False, port=5000)