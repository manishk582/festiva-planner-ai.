from agents.budget_agent import BudgetAgent
from agents.planner_agent import PlannerAgent
from agents.research_agent import ResearchAgent
from models.vendor_recommender import VendorRecommendationRequest, vendor_recommender

class FestivaOrchestrator:
    def __init__(self):
        self.planner = PlannerAgent()
        self.budget_agent = BudgetAgent()
        self.research_agent = ResearchAgent()
        
    def orchestrate(self, event_type: str, city: str, budget: float, preferences: str = None) -> dict:
        """Main entry point to coordinate the Multi-Agent System"""
        
        # 1. Budget Agent: predict and optimize budget allocation.
        budget_breakdown = self.budget_agent.optimize(
            event_type=event_type,
            city=city,
            budget=budget,
            preferences=preferences,
        )
        budget_breakdown_dict = budget_breakdown.model_dump()
        
        # 2. Research Agent: retrieve planning context.
        knowledge_context = self.research_agent.research(event_type, city, preferences)
        
        # 3. Planner Agent: generate the operating plan.
        plan = self.planner.generate_plan(
            event_type=event_type, 
            city=city, 
            budget=budget, 
            context=knowledge_context,
            preferences=preferences,
            budget_breakdown=budget_breakdown_dict,
        )

        # 4. Optimizer/Vendor layer: recommend vendors from local vendor data.
        vendor_request = VendorRecommendationRequest(
            event_type=event_type,
            city=city,
            budget_breakdown=budget_breakdown_dict,
            preferences=preferences,
            top_n=3,
        )
        vendor_recommendations = vendor_recommender.recommend(vendor_request)
        
        return {
            "plan_summary": plan["summary"],
            "timeline": plan["timeline"],
            "checklist": plan["checklist"],
            "budget_breakdown": budget_breakdown_dict,
            "vendor_categories": plan["vendor_categories"],
            "vendor_recommendations": {
                category: [vendor.model_dump() for vendor in vendors]
                for category, vendors in vendor_recommendations.items()
            },
            "knowledge_context": knowledge_context,
            "next_steps": plan["next_steps"],
        }
