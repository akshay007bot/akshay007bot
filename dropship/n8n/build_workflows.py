"""Generates the n8n workflow files in ./workflows. Run: python3 build_workflows.py"""
import json, os

ERR_ID = "rwErrorHandler01"
OUT = os.path.join(os.path.dirname(__file__), "workflows")

def http_node(path, name, pos=(460, 300)):
    return {"id": f"http-{path.strip('/').replace('/', '-')}", "name": name,
            "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": list(pos),
            "parameters": {"method": "POST", "url": "={{ $env.OPS_URL }}" + path,
                           "sendHeaders": True,
                           "headerParameters": {"parameters": [{"name": "X-Ops-Token", "value": "={{ $env.OPS_TOKEN }}"}]},
                           "options": {"timeout": 180000}}}

def schedule(rule, name):
    return {"id": "trigger", "name": name, "type": "n8n-nodes-base.scheduleTrigger",
            "typeVersion": 1.2, "position": [220, 300], "parameters": {"rule": {"interval": [rule]}}}

def wf(wid, name, trig, node, desc):
    return {"id": wid, "name": name, "active": False, "nodes": [trig, node],
            "connections": {trig["name"]: {"main": [[{"node": node["name"], "type": "main", "index": 0}]]}},
            "settings": {"executionOrder": "v1", "errorWorkflow": ERR_ID, "timezone": "Asia/Kolkata",
                         "saveDataSuccessExecution": "none"},
            "pinData": {}, "meta": {"description": desc}}

flows = [
    wf("rwOrderSync00001", "01 Orders – detect new orders & payments (every 5 min)",
       schedule({"field": "minutes", "minutesInterval": 5}, "Every 5 minutes"),
       http_node("/jobs/sync-orders", "Check store orders"),
       "New orders, payment verification, risk checks, automatic Qikink order placement with retries, COD confirmation, cancellations."),
    wf("rwShipments00001", "06 Shipping – Qikink status, tracking emails, delays, RTO (every 30 min)",
       schedule({"field": "minutes", "minutesInterval": 30}, "Every 30 minutes"),
       http_node("/jobs/shipments", "Check shipments at Qikink"),
       "Reads each open order at Qikink; emails tracking to the customer, completes the order, alerts on delay/RTO."),
    wf("rwInventory00001", "02 Inventory – supplier stock & price (every 6 h)",
       schedule({"field": "hours", "hoursInterval": 6}, "Every 6 hours"),
       http_node("/jobs/inventory", "Check supplier stock"),
       "Hides products the supplier is out of stock of; asks you if supplier prices change."),
    wf("rwHealth00000001", "03 Health – website, payments, backups (every 5 min)",
       schedule({"field": "minutes", "minutesInterval": 5}, "Every 5 minutes"),
       http_node("/jobs/health", "Run health checks"),
       "Alerts once when something breaks and once when it recovers."),
    wf("rwDailyReport001", "04 Daily report – sales & expenses (9 PM)",
       schedule({"field": "days", "daysInterval": 1, "triggerAtHour": 21, "triggerAtMinute": 0}, "Every day 21:00"),
       http_node("/jobs/daily-report", "Send daily report"),
       "One Telegram message per day with revenue, margin and net profit."),
    wf("rwContent0000001", "05 Marketing – weekly content drafts (Sun 11 AM)",
       schedule({"field": "weeks", "weeksInterval": 1, "triggerAtDay": [0], "triggerAtHour": 11, "triggerAtMinute": 0}, "Sundays 11:00"),
       http_node("/jobs/content", "Draft content ideas"),
       "Drafts only. Nothing is ever posted without you."),
]

err = {"id": ERR_ID, "name": "00 Error handler – tell me when an automation fails", "active": False,
       "nodes": [
           {"id": "err", "name": "When any workflow fails", "type": "n8n-nodes-base.errorTrigger",
            "typeVersion": 1, "position": [220, 300], "parameters": {}},
           {"id": "send", "name": "Send alert to ops", "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2,
            "position": [460, 300], "parameters": {
                "method": "POST", "url": "={{ $env.OPS_URL }}/event", "sendHeaders": True,
                "headerParameters": {"parameters": [{"name": "X-Ops-Token", "value": "={{ $env.OPS_TOKEN }}"}]},
                "sendBody": True, "specifyBody": "json",
                "jsonBody": "={{ JSON.stringify({ key: 'n8n-fail-' + $json.workflow.id + '-' + $now.toFormat('yyyy-MM-dd-HH'), severity: 'critical', kind: 'failure', title: 'Automation failed: ' + $json.workflow.name, body: ($json.execution && $json.execution.error ? $json.execution.error.message : 'unknown error') }) }}",
                "options": {}}}],
       "connections": {"When any workflow fails": {"main": [[{"node": "Send alert to ops", "type": "main", "index": 0}]]}},
       "settings": {"executionOrder": "v1"}, "pinData": {}}

os.makedirs(OUT, exist_ok=True)
for f in [err] + flows:
    fn = os.path.join(OUT, f["name"].split(" ")[0] + "-" + f["id"] + ".json")
    json.dump(f, open(fn, "w"), indent=2, ensure_ascii=False)
    print("wrote", fn)
