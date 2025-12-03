import logging
from src.agent.copywriting_agent import CopywritingAgent
from src.agent.vision_agent import VisionAgent
from src.agent.search_agent import SearchAgent
from src.agent.branding_agent import BrandingAgent
from src.agent.publication_agent import PublicationAgent
from src.models.data_models import CopywritingInput, BrandingInput, PublicationInput

logger = logging.getLogger(__name__)

class Orchestrator:
    def __init__(self):
        self.copy_agent = CopywritingAgent()
        self.vision_agent = VisionAgent()
        self.search_agent = SearchAgent()
        self.branding_agent = BrandingAgent()
        self.pub_agent = PublicationAgent()

    def run_campaign(self, product_description: str, image_path: str, logo_path: str, tone: str = "pro"):
        logger.info("Starting campaign...")
        
        # 1. Analyze Image
        vision_result = self.vision_agent.analyze_image(image_path)
        logger.info(f"Vision Analysis: {vision_result}")
        
        # 2. Search for similar images
        search_query = f"{vision_result.product_type} {vision_result.visual_features}"
        search_result = self.search_agent.search(search_query)
        logger.info(f"Search Results: {search_result}")
        
        # 3. Generate Copy
        # Generate for all platforms
        platforms = ["facebook", "instagram", "whatsapp"]
        copy_results = {}
        for platform in platforms:
            copy_out = self.copy_agent.generate_copy(product_description, tone, platform)
            copy_results[platform] = copy_out
        
        logger.info(f"Copy Generated: {copy_results}")
        
        # 4. Branding
        # Apply branding to the original image
        branding_out = self.branding_agent.process(image_path, "instagram") # Default to insta for now
        logger.info(f"Branded Image: {branding_out}")
        
        # 5. Publish
        # Publish to all platforms
        pub_status = {}
        for platform, copy_data in copy_results.items():
            if copy_data.text:
                pub_out = self.pub_agent.publish(copy_data.text, branding_out.processed_image_url, platform)
                pub_status[platform] = pub_out
            
        return {
            "vision": vision_result,
            "search": search_result,
            "copy": copy_results,
            "branded_image": branding_out,
            "publication": pub_status
        }
