from flask import Flask,request,jsonify

app=Flask(__name__)

@app.route('/')
def home():
    return jsonify({
        "message": "Hello, welcome to the Flask API!",
        "status": "success"
    })

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
    })


@app.route('/api/users', methods=['GET'])
def get_users():
    return jsonify({
        "users":[
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"},
            {"id": 3, "name": "Charlie"},
            {"id": 4, "name": "David"},
            {"id": 5, "name": "Eve"},
            {"id": 6, "name": "Ajay"}
        ]
    })

@app.route('/devops-tools',methods=['GET'])
def devops_list():
    return jsonify(
        {
        "devops_tools":[
            "Linux fundamentals",
            "Git and GitHub",
            "Docker",
            "Kubernetes",
            "python",
            "terraform",
            "ansible",
            "GCP"
            "ci/cd using githubactions,jenkins,cloudbuild",
            "monitoring using prometheus and grafana",

        ]
    }
    )