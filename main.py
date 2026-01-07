from flask import Flask, render_template, request
from dotenv import load_dotenv
import os
from google import genai
import json

load_dotenv()

app = Flask(__name__)

# Gemini Client
client = genai.Client(api_key=os.getenv("api"))


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        topic = request.form["topic"]
        difficulty = request.form["difficulty"]

        prompt = f"""
        Create 5 {difficulty} difficulty multiple choice questions on {topic}.
        Questions must match the difficulty level.

        STRICT JSON FORMAT:
        [
          {{
            "question": "",
            "options": ["", "", "", ""],
            "answer": "",
            "explanation": ""
          }}
        ]
        """

        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=prompt
        )

        quiz_data = json.loads(response.text)
        return render_template("quiz.html", quiz=quiz_data)

    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():
    results = []
    score = 0

    for key in request.form:
        if key.startswith("q"):
            user_answer = request.form.get(key)
            correct_answer = request.form.get(f"ans_{key}")
            explanation = request.form.get(f"exp_{key}")

            is_correct = user_answer == correct_answer
            if is_correct:
                score += 1

            results.append({
                "question": key,
                "user_answer": user_answer,
                "correct_answer": correct_answer,
                "is_correct": is_correct,
                "explanation": explanation
            })

    total = len(results)
    return render_template(
        "result.html",
        score=score,
        total=total,
        results=results
    )


if __name__ == "__main__":
    app.run(debug=True)