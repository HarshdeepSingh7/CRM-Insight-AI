from fastapi import APIRouter

from app.presentation.api.v1.endpoints import (
    auth,
    customers,
    health,
    users,
    companies,
    pipelines,
    deals,
    leads,
    billing,
    tickets,
    success,
    analytics,
    copilot
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(customers.router, prefix="/customers", tags=["Customers"])
api_router.include_router(health.router, prefix="/health", tags=["System Status"])
api_router.include_router(users.router, prefix="/users", tags=["User Management"])
api_router.include_router(companies.router, prefix="/companies", tags=["Company Management"])
api_router.include_router(pipelines.router, prefix="/pipelines", tags=["Pipeline Management"])
api_router.include_router(deals.router, prefix="/deals", tags=["Deals"])
api_router.include_router(leads.router, prefix="/leads", tags=["Leads"])
api_router.include_router(billing.router, prefix="/billing", tags=["Billing & Payments"])
api_router.include_router(tickets.router, prefix="/tickets", tags=["Help Desk Tickets"])
api_router.include_router(success.router, prefix="/success", tags=["Customer Success"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["BI & Analytics"])
api_router.include_router(copilot.router, prefix="/copilot", tags=["AI Copilot"])
