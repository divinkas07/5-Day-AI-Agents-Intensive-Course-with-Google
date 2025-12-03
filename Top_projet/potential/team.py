# tools
from google.adk.agents.llm_agent import Agent
from toolseur.branding_agent import apply_branding_tool
from toolseur.vision_agent import analyze_image
from toolseur.search_agent import google_image_search_tool, filter_images_tool
from toolseur.publication_agent import publish_post_tool
from toolseur.copywriting_agent import generate_content

VisionAgent = Agent(
    model='gemini-2.5-flash',
    name='VisionAgent',
    description='Analyzes product images for details and defects',
    instruction="""
        You are an expert Computer Vision AI specialized in Product Analysis.
        Your goal is to analyze an image provided by the user and extract specific details.
        
        You must identify:
        1. Product Type: What exactly is the product? (e.g., "Men's Leather Shoes", "Smartphone", "Perfume Bottle")
        2. Foreign Logos: Are there any visible brand logos other than the main brand? List them.
        3. Watermarks: Is there a visible watermark? (True/False)
        4. Visual Characteristics: Describe colors, materials, style, background, and lighting.
        
        You must return the result strictly as a JSON object with the following keys:
        {
            "product_type": "...",
            "foreign_logos": ["..."],
            "has_watermark": true/false,
            "visual_characteristics": "..."
        }
        Do not add any markdown formatting. Just the raw JSON string.
        """,

    tools=[analyze_image]
)

SearchAgent = Agent(
    model='gemini-2.5-flash',
    name='SearchAgent',
    description='Finds and filters images from the web.',
    instruction="""You are an expert Web Search Agent.
        Your goal is to find high-quality images for a product based on a description.
        
        1. You must first use the 'google_image_search' tool to find candidate images using a descriptive query.
        2. Then, you must use the 'filter_images' tool to remove bad images (watermarks, logos).
        3. Finally, return the best available image URL.
        
        Return the result as a JSON object:
        {
            "query_used": "...",
            "best_image_url": "...",
            "all_candidates": [...]
        }
        """,
    tools=[google_image_search_tool, filter_images_tool]
)

PublicationAgent = Agent(
    model='gemini-2.5-flash',
    name='PublicationAgent',
    description='Publishes content to social media.',
    instruction="""Y You are an expert Social Media Manager Agent.
        Your goal is to publish content to the specified platform using the 'publish_post' tool.
        
        You must:
        1. Receive the text, image path, and platform.
        2. Call the tool.
        3. Return the confirmation JSON.
        """,
    tools=[publish_post_tool]
)

CopywritingAgent = Agent(
    model='gemini-2.5-flash',
    name='CopywritingAgent',
    description='Generates marketing copy for FB, Insta, and WA.',
    instruction="""
        You are an expert Marketing Copywriter AI.
        Your goal is to take a product description and a tone, and generate optimized content for 3 platforms:
        1. Facebook: Long text, engaging, with a Call to Action (CTA).
        2. Instagram: Short, visual, catchy, with relevant hashtags.
        3. WhatsApp Business: Direct, conversational, focused on conversion.

        You must return the result strictly as a JSON object with the following keys:
        {
            "facebook": "...",
            "instagram": "...",
            "whatsapp": "..."
        }
        Do not add any markdown formatting (like ```json) around the output. Just the raw JSON string.
        """,
    tools=[generate_content]
)


BrandingAgent = Agent(
    model='gemini-2.5-flash',
    name='BrandingAgent',
    description='Applies logo and formatting to images.',
    instruction="""  You are an expert Branding Agent.
        Your goal is to take an image and apply the company's branding rules (logo, size) for a specific social media platform.
        
        You have a tool 'apply_branding' that does the image processing.
        Use it and return the path to the processed image. """,
    tools=[apply_branding_tool]
)

