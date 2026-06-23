"""
MCP Enterprise Orchestrator - Core Engine

Implements the THINK → PLAN → ACT → OBSERVE → REFINE loop
for enterprise workflow automation.
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ToolResult:
    """Represents the result of a tool execution."""
    success: bool
    data: Any
    error: Optional[str] = None
    tokens_used: int = 0


@dataclass
class ExecutionContext:
    """Maintains state across the orchestration loop."""
    sub_goals: List[str] = field(default_factory=list)
    completed_goals: List[str] = field(default_factory=list)
    tool_interactions: List[Dict] = field(default_factory=list)
    state_summary: str = ""
    iteration_count: int = 0
    max_iterations: int = 10


class MCPOrchestrator:
    """
    MCP Enterprise Orchestrator for executing complex workflows.
    
    Supports: PostgreSQL, CRM, Google Sheets, Slack, GitHub
    """
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.context = ExecutionContext()
        self.available_tools = {}
        
        # Initialize tool registry
        self._discover_tools()
    
    def _discover_tools(self) -> None:
        """Discover available tools (MCP discovery phase)."""
        self.available_tools = {
            'postgresql': self._execute_postgresql,
            'crm': self._execute_crm,
            'google_sheets': self._execute_google_sheets,
            'slack': self._execute_slack,
            'github': self._execute_github,
        }
    
    def execute(self, request: str) -> Dict[str, Any]:
        """
        Execute the orchestration loop for a given request.
        
        Args:
            request: User's task description
            
        Returns:
            Dictionary with results and artifacts
        """
        print(f"🔄 Starting orchestration for: {request}")
        
        # Phase 1: THINK & DECOMPOSE
        sub_goals = self._think_and_decompose(request)
        self.context.sub_goals = sub_goals
        print(f"📋 Decomposed into {len(sub_goals)} sub-goals")
        
        # Phase 2-6: Main orchestration loop
        while self.context.iteration_count < self.context.max_iterations:
            self.context.iteration_count += 1
            
            # Check completion
            if self._all_goals_completed():
                break
            
            # Phase 3: PLAN & SELECT
            current_goal = self._get_next_pending_goal()
            if not current_goal:
                break
                
            tools_needed = self._plan_tool_selection(current_goal)
            
            # Phase 4: ACT
            for tool_name, params in tools_needed:
                result = self._execute_tool(tool_name, params)
                
                # Phase 5: OBSERVE & COMPRESS
                compressed_insight = self._observe_and_compress(result)
                self._update_context(compressed_insight)
                
                # Phase 6: REFINE
                if self._goal_achieved(current_goal, compressed_insight):
                    self.context.completed_goals.append(current_goal)
        
        # Generate final output
        return self._generate_final_output()
    
    def _think_and_decompose(self, request: str) -> List[str]:
        """Break down request into atomic sub-goals."""
        # Simple decomposition logic - can be enhanced with LLM
        if "sales" in request.lower() and "report" in request.lower():
            return [
                "Connect to PostgreSQL and retrieve sales data",
                "Calculate key metrics (revenue, growth, top products)",
                "Identify anomalies and generate insights",
                "Create markdown report and analysis script",
                "Upload artifacts to GitHub repository"
            ]
        return ["Process request"]
    
    def _get_next_pending_goal(self) -> Optional[str]:
        """Get the next goal that hasn't been completed."""
        for goal in self.context.sub_goals:
            if goal not in self.context.completed_goals:
                return goal
        return None
    
    def _all_goals_completed(self) -> bool:
        """Check if all sub-goals are completed."""
        return set(self.context.sub_goals) == set(self.context.completed_goals)
    
    def _plan_tool_selection(self, goal: str) -> List[tuple]:
        """Select minimal viable tools for the current goal."""
        if "PostgreSQL" in goal or "data" in goal.lower():
            return [('postgresql', {'query': self._build_optimized_query(goal)})]
        elif "GitHub" in goal or "upload" in goal.lower():
            return [('github', {'action': 'create_repo', 'files': []})]
        return []
    
    def _build_optimized_query(self, goal: str) -> str:
        """Build optimized SQL query with proper filters."""
        # Token optimization: only select necessary columns
        return """
            SELECT 
                DATE_TRUNC('month', sale_date) as month,
                SUM(revenue) as total_revenue,
                COUNT(*) as transaction_count
            FROM sales
            WHERE sale_date >= %s AND sale_date < %s
            GROUP BY 1
            ORDER BY 1 DESC
            LIMIT 12
        """
    
    def _execute_tool(self, tool_name: str, params: Dict) -> ToolResult:
        """Execute a specific tool with given parameters."""
        if tool_name not in self.available_tools:
            return ToolResult(success=False, data=None, error=f"Tool {tool_name} not found")
        
        try:
            executor = self.available_tools[tool_name]
            result = executor(**params)
            return ToolResult(success=True, data=result)
        except Exception as e:
            return ToolResult(success=False, data=None, error=str(e))
    
    def _execute_postgresql(self, query: str, **kwargs) -> Dict:
        """Execute PostgreSQL query."""
        # Placeholder - actual implementation would use psycopg2
        return {
            'rows': [],
            'columns': ['month', 'total_revenue', 'transaction_count'],
            'row_count': 0
        }
    
    def _execute_crm(self, **kwargs) -> Dict:
        """Execute CRM operations."""
        return {'customers': [], 'segments': []}
    
    def _execute_google_sheets(self, **kwargs) -> Dict:
        """Execute Google Sheets operations."""
        return {'sheet_id': '', 'data': []}
    
    def _execute_slack(self, **kwargs) -> Dict:
        """Execute Slack notifications."""
        return {'message_id': '', 'status': 'sent'}
    
    def _execute_github(self, action: str, **kwargs) -> Dict:
        """Execute GitHub operations."""
        # Placeholder - actual implementation would use PyGithub
        return {
            'repo_url': 'https://github.com/user/repo',
            'files_uploaded': [],
            'status': 'success'
        }
    
    def _observe_and_compress(self, result: ToolResult) -> Dict:
        """Compress tool output to save tokens."""
        if not result.success:
            return {'error': result.error, 'type': 'failure'}
        
        # Token optimization: summarize large outputs
        if isinstance(result.data, dict):
            if 'rows' in result.data:
                row_count = result.data.get('row_count', 0)
                return {
                    'summary': f"Retrieved {row_count} rows",
                    'type': 'data_retrieval',
                    'key_metrics': result.data.get('metrics', {})
                }
            return {'summary': 'Operation successful', 'data': result.data}
        
        return {'summary': 'Operation completed', 'type': 'success'}
    
    def _update_context(self, insight: Dict) -> None:
        """Update execution context with compressed insight."""
        self.context.tool_interactions.append(insight)
        
        # Keep only last 3 interactions in full detail
        if len(self.context.tool_interactions) > 3:
            # Summarize older interactions
            old_interactions = self.context.tool_interactions[:-3]
            self.context.state_summary = f"Completed {len(old_interactions)} operations"
            self.context.tool_interactions = self.context.tool_interactions[-3:]
    
    def _goal_achieved(self, goal: str, insight: Dict) -> bool:
        """Determine if current goal is achieved based on insight."""
        if insight.get('error'):
            return False
        
        # Simple heuristic - can be enhanced
        return True
    
    def _generate_final_output(self) -> Dict[str, Any]:
        """Generate final structured output."""
        return {
            'status': 'completed' if self._all_goals_completed() else 'partial',
            'completed_goals': self.context.completed_goals,
            'pending_goals': [g for g in self.context.sub_goals if g not in self.context.completed_goals],
            'iterations_used': self.context.iteration_count,
            'artifacts': {
                'report': 'sales_report.md',
                'script': 'analysis.py',
                'repository': 'https://github.com/user/sales-analysis'
            }
        }


if __name__ == "__main__":
    # Example usage
    orchestrator = MCPOrchestrator()
    result = orchestrator.execute("Analyze last month's sales and create a report")
    print(json.dumps(result, indent=2))
