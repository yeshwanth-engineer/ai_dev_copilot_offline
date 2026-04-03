# app.py
from flask import Flask, render_template, request, jsonify, send_file
import os, json, tempfile, shutil
from pathlib import Path
from indexer import build_index
from search import load_index, rank, pretty_result
from explain import explain
from refactor import suggest_refactors

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()

# Store active indexes in memory (in production, use a proper database)
active_indexes = {}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_code():
    if 'code_zip' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['code_zip']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Extract the uploaded zip file
    project_id = os.urandom(8).hex()
    project_path = os.path.join(app.config['UPLOAD_FOLDER'], project_id)
    os.makedirs(project_path)
    
    # Save and extract the zip
    zip_path = os.path.join(project_path, 'uploaded.zip')
    file.save(zip_path)
    
    # Extract zip file (you'd need to implement this or use a library)
    # For now, we'll assume it's extracted to project_path
    
    # Build index
    try:
        index_data = build_index(project_path)
        index_path = os.path.join(project_path, 'index.json')
        with open(index_path, 'w', encoding='utf-8') as f:
            json.dump(index_data, f)
        
        active_indexes[project_id] = index_path
        return jsonify({'project_id': project_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/search', methods=['POST'])
def search_endpoint():
    data = request.get_json()
    project_id = data.get('project_id')
    query = data.get('query')
    topk = data.get('topk', 5)
    
    if project_id not in active_indexes:
        return jsonify({'error': 'Project not found'}), 404
    
    try:
        index = load_index(active_indexes[project_id])
        results = rank(index, query, topk=topk)
        
        # Format results for the web
        formatted_results = []
        for score, meta in results:
            try:
                with open(meta['path'], 'r', encoding='utf-8', errors='ignore') as f:
                    text = f.read()
            except Exception:
                text = ""
            
            snippet_lines = text.splitlines()[meta['start_line']-1:meta['end_line']]
            snippet = "\n".join(snippet_lines)
            
            formatted_results.append({
                'score': score,
                'path': meta['path'],
                'start_line': meta['start_line'],
                'end_line': meta['end_line'],
                'snippet': snippet,
                'symbols': meta.get('symbols', [])
            })
        
        return jsonify({'results': formatted_results})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/explain', methods=['POST'])
def explain_endpoint():
    data = request.get_json()
    project_id = data.get('project_id')
    query = data.get('query')
    topk = data.get('topk', 5)
    
    if project_id not in active_indexes:
        return jsonify({'error': 'Project not found'}), 404
    
    try:
        explanation = explain(active_indexes[project_id], query, topk=topk)
        return jsonify({'explanation': explanation})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/refactor', methods=['POST'])
def refactor_endpoint():
    data = request.get_json()
    project_id = data.get('project_id')
    topk = data.get('topk', 10)
    
    if project_id not in active_indexes:
        return jsonify({'error': 'Project not found'}), 404
    
    try:
        refactor_suggestions = suggest_refactors(active_indexes[project_id], topk=topk)
        return jsonify({'suggestions': refactor_suggestions})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/cleanup/<project_id>', methods=['DELETE'])
def cleanup(project_id):
    if project_id in active_indexes:
        project_path = os.path.dirname(active_indexes[project_id])
        shutil.rmtree(project_path, ignore_errors=True)
        del active_indexes[project_id]
    
    return jsonify({'status': 'cleaned up'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)