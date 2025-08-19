from flask import Flask, render_template, request, jsonify
import requests
import json


app = Flask(__name__)

GEMINI_API_KEY = "AIzaSyCbjgGq02axbk_0gTChSKudhzxhnofSkCI"


def search_wikipedia(query):
    url = "https://es.wikipedia.org/api/rest_v1/page/summary/" + query.replace(" ", "_")
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        if "extract" in data and data["extract"]:
            return data["extract"]
    return None



def search_gemini(question):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": GEMINI_API_KEY
    }
    # Instrucción para forzar español
    prompt = f"Responde SIEMPRE en español y de forma clara. {question}"
    payload = {
        "contents": [
            {"parts": [{"text": prompt}]}
        ]
    }
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        if response.status_code == 200:
            data = response.json()
            answer = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
            # Convertir Markdown a HTML para negritas
            if answer:
                answer = answer.replace('**', '<b>').replace('<b><b>', '</b>').replace('</b><b>', '')
            return answer.strip() if answer else None
        else:
            return f"Error Gemini: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Excepción: {str(e)}"


@app.route("/")
def index():
    return render_template("index.html")

@app.route("/empty")
def empty():
    return render_template("empty.html")






@app.route("/ask", methods=["POST"])
def ask():
    question = request.form.get("question", "")
    if not question.strip():
        return jsonify({"answer": "Por favor, escribe una pregunta."})
    answer = search_gemini(question)
    if not answer:
        answer = "Lo siento, no encontré información sobre eso."
    return jsonify({"answer": answer})

if __name__ == "__main__":
    app.run(debug=True)
