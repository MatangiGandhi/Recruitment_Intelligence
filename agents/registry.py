"""Central lookup of agent_name -> agent instance, used by the AI Agent
Command Center views and the approve/reject flow."""
from .analytics_dashboard_agent import AnalyticsDashboardAgent
from .candidate_matching_agent import CandidateMatchingAgent
from .freelancer_management_agent import FreelancerManagementAgent
from .interview_coordination_agent import InterviewCoordinationAgent
from .notification_followup_agent import NotificationFollowUpAgent
from .reporting_agent import ReportingAgent
from .resume_collection_agent import ResumeCollectionAgent
from .resume_parsing_agent import ResumeParsingAgent

AGENT_REGISTRY = {
    "RESUME_COLLECTION": ResumeCollectionAgent(),
    "RESUME_PARSING": ResumeParsingAgent(),
    "CANDIDATE_MATCHING": CandidateMatchingAgent(),
    "FREELANCER_MANAGEMENT": FreelancerManagementAgent(),
    "INTERVIEW_COORDINATION": InterviewCoordinationAgent(),
    "NOTIFICATION_FOLLOWUP": NotificationFollowUpAgent(),
    "ANALYTICS_DASHBOARD": AnalyticsDashboardAgent(),
    "REPORTING": ReportingAgent(),
}

# Agents that operate on a single candidate vs. a whole-pipeline batch run —
# drives whether the Command Center UI asks for a candidate first.
CANDIDATE_SCOPED_AGENTS = {
    "RESUME_PARSING", "CANDIDATE_MATCHING", "FREELANCER_MANAGEMENT", "INTERVIEW_COORDINATION",
}
BATCH_AGENTS = {"RESUME_COLLECTION", "NOTIFICATION_FOLLOWUP", "ANALYTICS_DASHBOARD", "REPORTING"}


def get_agent(agent_name):
    return AGENT_REGISTRY.get(agent_name)
