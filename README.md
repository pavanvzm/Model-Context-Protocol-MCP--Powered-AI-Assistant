# MCP Enterprise Orchestrator

A Model Context Protocol (MCP) powered AI assistant for enterprise workflows including sales analysis, CRM integration, and automated reporting.

## Features

- **PostgreSQL Integration**: Query structured historical data with optimized filters
- **CRM Integration**: Customer metadata and segmentation
- **Google Sheets**: Collaborative data staging
- **Slack Notifications**: Stakeholder alerts
- **GitHub Automation**: Repository creation and artifact storage
- **Token Optimization**: Lazy loading, schema pruning, context window management

## Project Structure

```
mcp-orchestrator/
├── mcp_orchestrator.py      # Core MCP orchestrator engine
├── analysis.py              # Sample sales analysis script
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── LICENSE                 # MIT License
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### MCP Orchestrator

```python
from mcp_orchestrator import MCPOrchestrator

orchestrator = MCPOrchestrator()
result = orchestrator.execute("Analyze last month's sales and create a report")
```

### Sales Analysis

```python
from analysis import SalesAnalyzer

analyzer = SalesAnalyzer(db_config={
    'host': 'localhost',
    'database': 'sales_db',
    'user': 'your_user',
    'password': 'your_password'
})

report = analyzer.generate_report(year=2024, month=1)
print(report)
```

## Configuration

Set environment variables for database connections:

```bash
export DB_HOST=localhost
export DB_NAME=sales_db
export DB_USER=your_user
export DB_PASSWORD=your_password
export GITHUB_TOKEN=your_github_token
```

## License

MIT License - see LICENSE file for details.
