from flask import Flask, request, jsonify, render_template_string
from src.agent.copywriting_agent import CopywritingAgent
from src.agent.vision_agent import VisionAgent
from src.agent.search_agent import SearchAgent
from src.agent.branding_agent import BrandingAgent
from src.agent.publication_agent import PublicationAgent
from src.models.data_models import CopywritingInput
import os

app = Flask(__name__)

# Initialize agents
copy_agent = CopywritingAgent()
vision_agent = VisionAgent()
search_agent = SearchAgent()
branding_agent = BrandingAgent()
pub_agent = PublicationAgent()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Capstone Marketing Dashboard (ADK)</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; margin: 20px; background: #f4f4f9; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #333; text-align: center; }
        .section { margin-bottom: 30px; border-bottom: 1px solid #eee; padding-bottom: 20px; }
        label { display: block; margin-top: 10px; font-weight: bold; }
        input, textarea, select { width: 100%; padding: 10px; margin-top: 5px; border: 1px solid #ddd; border-radius: 4px; box-sizing: border-box; }
        button { background: #4285f4; color: white; padding: 12px 20px; border: none; border-radius: 4px; cursor: pointer; margin-top: 15px; width: 100%; font-size: 16px; }
        button:hover { background: #3367d6; }
        .result { background: #f8f9fa; padding: 15px; margin-top: 15px; border-left: 4px solid #4285f4; border-radius: 4px; }
        pre { white-space: pre-wrap; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 AI Marketing Agents (ADK)</h1>

        <div class="section">
            <h2>1. Product Input & Copywriting</h2>
            <form id="productForm">
                <label>Description:</label>
                <textarea id="description" rows="3" placeholder="Enter product description"></textarea>
                <label>Tone:</label>
                <select id="tone">
                    <option value="pro">Professional</option>
                    <option value="jeune">Young & Dynamic</option>
                    <option value="luxe">Luxury</option>
                    <option value="local">Local</option>
                </select>
                <button type="submit">Generate Copy</button>
            </form>
            <div id="copyResult" class="result" style="display:none;"></div>
        </div>

        <div class="section">
            <h2>2. Vision Analysis</h2>
            <input type="text" id="imagePath" placeholder="Absolute path to image file">
            <button id="analyzeBtn">Analyze Image</button>
            <div id="visionResult" class="result" style="display:none;"></div>
        </div>

        <div class="section">
            <h2>3. Search Similar Images</h2>
            <input type="text" id="searchQuery" placeholder="Search query">
            <button id="searchBtn">Search</button>
            <div id="searchResult" class="result" style="display:none;"></div>
        </div>

        <div class="section">
            <h2>4. Apply Branding</h2>
            <input type="text" id="brandImagePath" placeholder="Image path to brand">
            <button id="brandBtn">Apply Branding</button>
            <div id="brandResult" class="result" style="display:none;"></div>
        </div>

        <div class="section">
            <h2>5. Publish</h2>
            <select id="platform">
                <option value="facebook">Facebook</option>
                <option value="instagram">Instagram</option>
                <option value="whatsapp">WhatsApp</option>
            </select>
            <textarea id="content" rows="3" placeholder="Content to publish"></textarea>
            <button id="publishBtn">Publish</button>
            <div id="publishResult" class="result" style="display:none;"></div>
        </div>
    </div>

    <script>
        const showResult = (id, data) => {
            const el = document.getElementById(id);
            el.innerHTML = `<pre>${JSON.stringify(data, null, 2)}</pre>`;
            el.style.display = 'block';
        };

        document.getElementById('productForm').onsubmit = async (e) => {
            e.preventDefault();
            const desc = document.getElementById('description').value;
            const tone = document.getElementById('tone').value;
            
            // Generate for all platforms
            const platforms = ['facebook', 'instagram', 'whatsapp'];
            const results = {};
            
            for (const p of platforms) {
                const res = await fetch('/generate_copy', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({description: desc, tone: tone, platform: p})
                });
                results[p] = await res.json();
            }
            showResult('copyResult', results);
        };

        document.getElementById('analyzeBtn').onclick = async () => {
            const path = document.getElementById('imagePath').value;
            const res = await fetch('/analyze_image', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({image_path: path})
            });
            showResult('visionResult', await res.json());
        };

        document.getElementById('searchBtn').onclick = async () => {
            const query = document.getElementById('searchQuery').value;
            const res = await fetch('/search_images', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({query: query})
            });
            showResult('searchResult', await res.json());
        };

        document.getElementById('brandBtn').onclick = async () => {
            const path = document.getElementById('brandImagePath').value;
            const res = await fetch('/apply_branding', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({image_path: path, platform: 'instagram'})
            });
            showResult('brandResult', await res.json());
        };

        document.getElementById('publishBtn').onclick = async () => {
            const platform = document.getElementById('platform').value;
            const content = document.getElementById('content').value;
            const res = await fetch('/publish', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({platform: platform, content: content, image_url: 'mock_url'})
            });
            showResult('publishResult', await res.json());
        };
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/generate_copy', methods=['POST'])
def generate_copy():
    data = request.json
    # description, tone, platform
    result = copy_agent.generate_copy(data['description'], data['tone'], data['platform'])
    return jsonify(result.dict())

@app.route('/analyze_image', methods=['POST'])
def analyze_image():
    data = request.json
    image_path = data.get('image_path', "capston_projet/src/agent/Mukokai_agent/Image_8cqjsu8cqjsu8cqj.png")
    result = vision_agent.analyze_image(image_path)
    return jsonify(result.dict())

@app.route('/search_images', methods=['POST'])
def search_images():
    data = request.json
    result = search_agent.search(data['query'])
    return jsonify(result.dict())

@app.route('/apply_branding', methods=['POST'])
def apply_branding():
    data = request.json
    # image_path, platform
    result = branding_agent.process(data['image_path'], data['platform'])
    return jsonify(result.dict())

@app.route('/publish', methods=['POST'])
def publish():
    data = request.json
    # text, image_url, platform
    result = pub_agent.publish(data['content'], data['image_url'], data['platform'])
    return jsonify(result.dict())

if __name__ == '__main__':
    app.run(debug=True, port=5000)
