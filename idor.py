from flask import Flask, request, session, jsonify, render_template_string

app = Flask(__name__)
app.secret_key = 'super_secret_key'

INVOICES = {
    "001": {"id": "001", "user_id": "user_a", "cost": 1200, "create_date": "2026-07-01", "details": "Consulting Services"},
    "002": {"id": "002", "user_id": "user_b", "cost": 850, "create_date": "2026-07-02", "details": "Office Supplies"},
    "003": {"id": "003", "user_id": "user_a", "cost": 4500, "create_date": "2026-07-05", "details": "Software License"},
    "004": {"id": "004", "user_id": "user_b", "cost": 3100, "create_date": "2026-07-10", "details": "Hardware Maintenance"},
    "007": {"id": "007", "user_id": "user_a", "cost": 9500, "create_date": "2026-07-15", "details": "Server Cloud Migration"},
    "008": {"id": "008", "user_id": "user_b", "cost": 150, "create_date": "2026-07-20", "details": "Domain Renewal"},
}

ITEMS = {
    "tshirt": {"name": "Google Security T-Shirt", "price": 50.0},
    "cap": {"name": "Mandiant Security Cap", "price": 30.0},
    "sticker": {"name": "Wiz Cloud Defender Sticker", "price": 10.0}
}

CODE_IDOR = """@app.route('/idor_view', methods=['GET'])
def idor_view():
    current_user = session.get('user_id')
    if not current_user:
        session['idor_error'] = "Please login first"
        return idor_demo()
        
    invoice_id = request.args.get('invoice_id')
    invoice = INVOICES.get(invoice_id)
    if not invoice:
        session['idor_error'] = "Invoice not found"
        return idor_demo()
        
    session['idor_result'] = invoice
    return idor_demo()"""

CODE_BUSINESS = """@app.route('/business_checkout', methods=['POST'])
def business_checkout():
    item_id = request.form.get('item_id')
    raw_quantity = request.form.get('quantity')
    item = ITEMS.get(item_id)
    
    try:
        quantity = int(raw_quantity)
    except (ValueError, TypeError):
        session['biz_error'] = "Invalid quantity format"
        return business_demo()
        
    total_cost = item['price'] * quantity
    
    if session['balance'] < total_cost:
        session['biz_error'] = "Insufficient balance"
        return business_demo()
        
    session['balance'] -= total_cost
    return business_demo()"""

LAYOUT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Security Demo Portal</title>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/themes/prism-tomorrow.min.css" rel="stylesheet" />
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 0; background-color: #f4f6f9; color: #333; }
        .header { background-color: #1a73e8; color: white; padding: 20px; text-align: center; }
        .container { display: flex; min-height: calc(100vh - 80px); }
        .left-pane { flex: 1.3; padding: 30px; box-sizing: border-box; border-right: 1px solid #ddd; background-color: #fff; overflow-y: auto; }
        .right-pane { flex: 1; padding: 30px; box-sizing: border-box; background-color: #1e1e1e; color: #fff; overflow-y: auto; display: flex; flex-direction: column; }
        .box { border: 1px solid #ccc; padding: 25px; border-radius: 8px; background-color: #fff; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
        button { margin: 5px 0; padding: 10px 15px; border: none; border-radius: 4px; cursor: pointer; font-weight: bold; }
        .btn-login { background-color: #34a853; color: white; }
        .btn-logout { background-color: #ea4335; color: white; }
        .btn-submit { background-color: #1a73e8; color: white; width: 100%; }
        .btn-fix { background-color: #fbbc05; color: #000; font-size: 1.05em; padding: 12px 20px; width: 100%; box-shadow: 0 2px 5px rgba(0,0,0,0.2); }
        input { padding: 8px; width: 60px; margin-right: 10px; border: 1px solid #ccc; border-radius: 4px; }
        .result { margin-top: 20px; padding: 15px; background-color: #e8f0fe; border-left: 6px solid #1a73e8; border-radius: 4px; color: #1a73e8; }
        .error { margin-top: 20px; padding: 15px; background-color: #fce8e6; border-left: 6px solid #ea4335; color: #c5221f; border-radius: 4px; }
        .store-item { border: 1px solid #ddd; padding: 15px; margin: 15px 0; border-radius: 4px; background-color: #fafafa; display: flex; justify-content: space-between; align-items: center; }
        .history { margin-top: 25px; border-top: 2px solid #eee; padding-top: 15px; }
        .history-item { font-size: 0.95em; color: #555; margin-bottom: 5px; }
        .info-list { margin-top: 15px; font-size: 0.95em; color: #555; background-color: #f1f3f4; padding: 10px; border-radius: 4px; }
        .nav-btn { background-color: #5f6368; color: white; text-decoration: none; padding: 8px 12px; border-radius: 4px; font-size: 0.9em; display: inline-block; margin-bottom: 15px; }
        .tab-btn { padding: 10px 20px; text-decoration: none; color: #555; background: #ddd; border-radius: 5px 5px 0 0; display: inline-block; font-weight: bold; margin-right: 5px; }
        .tab-btn.active { background: #1a73e8; color: white; }
        .terminal { background-color: #121212; color: #00ff00; padding: 15px; border-radius: 6px; font-family: monospace; font-size: 0.95em; margin: 10px 0; white-space: pre-wrap; border: 1px solid #333; }
        .terminal-sast { color: #aaaaaa; border-color: #555; }
        pre { margin: 0; white-space: pre-wrap; word-wrap: break-word; }
        h3.code-title { color: #fbbc05; margin-top: 0; }
        .highlight-desc { color: #ff8787; font-weight: bold; margin-top: 20px; border-top: 1px solid #444; padding-top: 15px; }
        
        /* Report Styled Classes */
        .report-card { background: #fdfdfd; border: 1px solid #e0e0e0; border-radius: 6px; padding: 20px; margin-top: 15px; }
        .report-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 15px; }
        .report-item { font-size: 0.9em; }
        .report-label { color: #666; font-weight: bold; }
        .badge { display: inline-block; padding: 3px 8px; border-radius: 4px; font-size: 0.85em; font-weight: bold; color: white; }
        .badge-danger { background-color: #d93025; }
        .badge-success { background-color: #188038; }
        .section-divider { margin: 20px 0; border: 0; border-top: 1px solid #eee; }

        /* Right Pane Tabs Styling */
        .right-pane-tabs { display: flex; gap: 8px; margin-bottom: 20px; border-bottom: 1px solid #333; padding-bottom: 10px; }
        .right-tab-btn {
            background: transparent;
            color: #888;
            border: none;
            padding: 8px 14px;
            font-size: 0.85em;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.2s;
            border-radius: 4px;
        }
        .right-tab-btn:hover {
            color: #fff;
            background-color: rgba(255,255,255,0.05);
        }
        .right-tab-btn.active {
            color: #00d2ff;
            background-color: rgba(0, 210, 255, 0.1);
            border: 1px solid rgba(0, 210, 255, 0.25);
        }
        .right-tab-content { display: none; }
        .right-tab-content.active { display: block; }
        
        .report-card-dark { background: #252526; border: 1px solid #333; border-radius: 6px; padding: 20px; margin-top: 15px; }
        .report-item-dark { font-size: 0.95em; color: #ccc; margin-bottom: 8px; }
        .report-label-dark { color: #888; font-weight: 600; }
        .badge-info { background-color: #1a73e8; }
    </style>
</head>
<body>
    <div class="header">
        <h1>AI Remediation Demo Portal</h1>
    </div>
    <div class="container">
        <div class="left-pane">
            <a href="/" class="nav-btn">← Back to Menu</a>
            {{ demo_html | safe }}
        </div>
        <div class="right-pane">
            {% if show_tabs %}
            <div class="right-pane-tabs">
                <button class="right-tab-btn active" onclick="switchRightTab('code', event)">Vulnerable Code</button>
                <button class="right-tab-btn" onclick="switchRightTab('scan', event)">CodeMender Scan</button>
                <button class="right-tab-btn" onclick="switchRightTab('validate', event)">Sandbox Validate</button>
                <button class="right-tab-btn" onclick="switchRightTab('fix', event)">CodeMender Fix</button>
            </div>
            
            <div id="right-tab-code" class="right-tab-content active">
                <h3 class="code-title">Vulnerable Source Code (Backend)</h3>
                <p style="color: #aaa; font-size: 0.9em; margin-bottom: 15px;">Review the logical flow causing this vulnerability. Traditional SAST ignores this code because the syntax is correct.</p>
                <pre><code class="language-python">{{ code_snippet }}</code></pre>
                <div class="highlight-desc">
                    🚨 {{ vulnerability_explanation }}
                </div>
            </div>

            <div id="right-tab-scan" class="right-tab-content">
                <h3 style="color: #00d2ff; margin-top: 0;">CodeMender Autonomous Scan</h3>
                <p style="color: #aaa; font-size: 0.9em; margin-bottom: 15px;">CodeMender semantic reasoning engine finds logical & authorization flaws invisible to standard SAST.</p>
                <div class="terminal" style="border-color: #00d2ff; color: #00ff00;">$ codemender find --path=idor.py --target={{ cm_target }}

[+] AI Semantic Engine analyzing logic flow...
[!] DETECTED HIGH SEVERITY VULNERABILITY:
    Type: {{ vuln_type }}
    Reason: {{ vuln_reason }}
    Confidence: High (Requires verification)</div>
                
                <div class="report-card-dark">
                    <h4 style="margin-top: 0; color: #fff; border-bottom: 1px solid #333; padding-bottom: 8px;">Analysis Metrics</h4>
                    <div style="display: grid; grid-template-columns: 1fr; gap: 8px; margin-top: 12px;">
                        <div class="report-item-dark"><span class="report-label-dark">Vulnerability Target:</span> {{ cm_target }}</div>
                        <div class="report-item-dark"><span class="report-label-dark">Security Severity:</span> <span class="badge badge-danger">{{ severity }}</span></div>
                        <div class="report-item-dark"><span class="report-label-dark">Vulnerability Vector:</span> {{ vector }}</div>
                        <div class="report-item-dark"><span class="report-label-dark">Potential Impact:</span> {{ impact }}</div>
                    </div>
                </div>
            </div>

            <div id="right-tab-validate" class="right-tab-content">
                <h3 style="color: #fbbc05; margin-top: 0;">Sandbox Exploit Validation</h3>
                <p style="color: #aaa; font-size: 0.9em; margin-bottom: 15px;">CodeMender spawns an ephemeral sandbox, compiles the PoC exploit script, and executes it against the local build to confirm exploitability.</p>
                <div class="terminal" style="border-color: #fbbc05; color: #ff8b00;">{{ validation_log }}</div>
                
                <h4 style="color: #fff; margin-top: 20px; margin-bottom: 10px; border-bottom: 1px solid #333; padding-bottom: 8px;">Proof-of-Concept (PoC) Python Script</h4>
                <pre><code class="language-python">{{ poc_script }}</code></pre>
            </div>

            <div id="right-tab-fix" class="right-tab-content">
                <h3 style="color: #34a853; margin-top: 0;">CodeMender Remediation</h3>
                <p style="color: #aaa; font-size: 0.9em; margin-bottom: 15px;">CodeMender synthesizes a targeted patch, applies it inside the sandbox, and runs verification checks to ensure no regressions occur.</p>
                <div class="report-card-dark" style="border-color: #34a853;">
                    <div class="report-item-dark"><span class="report-label-dark">Status:</span> <span class="badge badge-success">PATCHED & VERIFIED</span></div>
                </div>
                <h4 style="color: #fff; margin-top: 20px; margin-bottom: 10px; border-bottom: 1px solid #333; padding-bottom: 8px;">Generated Git Diff Patch</h4>
                <pre><code class="language-diff">{{ diff_content }}</code></pre>
            </div>
            {% else %}
            <h3 class="code-title">Vulnerable Source Code (Backend)</h3>
            <p style="color: #aaa; font-size: 0.9em; margin-bottom: 15px;">Review the logical flow causing this vulnerability. Traditional SAST ignores this code because the syntax is correct.</p>
            <pre><code class="language-python">{{ code_snippet }}</code></pre>
            <div class="highlight-desc">
                🚨 {{ vulnerability_explanation }}
            </div>
            {% endif %}
        </div>
    </div>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/prism.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/components/prism-python.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/components/prism-diff.min.js"></script>
    <script>
    function switchRightTab(tabId, evt) {
        // Hide all right tab contents
        document.querySelectorAll('.right-tab-content').forEach(el => el.classList.remove('active'));
        // Remove active class from all buttons
        document.querySelectorAll('.right-tab-btn').forEach(el => el.classList.remove('active'));
        
        // Show active tab content
        document.getElementById('right-tab-' + tabId).classList.add('active');
        // Add active class to clicked button
        evt.currentTarget.classList.add('active');
        
        // Trigger Prism highlighting in case it needs refresh
        if (typeof Prism !== 'undefined') {
            Prism.highlightAll();
        }
    }
    </script>
</body>
</html>
"""

INDEX_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Security Demo Menu</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 0; background-color: #f4f6f9; color: #333; }
        .header { background-color: #1a73e8; color: white; padding: 40px; text-align: center; }
        .menu-container { max-width: 700px; margin: 50px auto; padding: 20px; background: white; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        .menu-item { display: block; background-color: #f1f3f4; border: 1px solid #ccc; border-radius: 6px; padding: 20px; margin-bottom: 15px; text-decoration: none; color: #333; transition: background 0.2s; }
        .menu-item:hover { background-color: #e8f0fe; border-color: #1a73e8; }
        .menu-item h3 { margin: 0 0 10px 0; color: #1a73e8; }
        .menu-item p { margin: 0; color: #5f6368; font-size: 0.95em; }
        .showcase-badge { background: #ea4335; color: white; font-size: 0.75em; padding: 3px 8px; border-radius: 12px; vertical-align: middle; margin-left: 5px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>AI Remediation & Security Governance Demo</h1>
        <p>Interactive vulnerability showcase comparing traditional SAST with Agentic AI Remediation (CodeMender)</p>
    </div>
    <div class="menu-container">
        <h2>Select a Demo Scenario:</h2>
        
        <a href="/idor_demo" class="menu-item">
            <h3>1. IDOR (Insecure Direct Object Reference)</h3>
            <p>Bypass vertical and horizontal authorization boundaries to view unauthorized invoices of other users.</p>
        </a>
        
        <a href="/business_demo" class="menu-item">
            <h3>2. Business Logic Flow Flaw</h3>
            <p>Exploit integer calculations with negative values in the checkout pipeline to illicitly increase account balances.</p>
        </a>

        <a href="/scan_showcase?target=idor" class="menu-item" style="border-left: 6px solid #34a853;">
            <h3>3. SAST vs CodeMender Showcase (Find & Fix) <span class="showcase-badge">AI CORE</span></h3>
            <p>Direct live contrast demonstrating why traditional SAST tools fail to identify logic flaws, while CodeMender autonomously verifies via Sandbox and issues secure code fixes.</p>
        </a>
    </div>
</body>
</html>
"""

IDOR_UI = """
<h2>Enterprise Invoice Portal</h2>
<div class="box">
    <p>Current Session User: <span style="color: blue; font-weight: bold;">{{ current_user if current_user else 'None (Guest)' }}</span></p>
    <div>
        <form action="/idor_login" method="POST" style="display:inline;">
            <input type="hidden" name="username" value="user_a">
            <button type="submit" class="btn-login">Login as User A</button>
        </form>
        <form action="/idor_login" method="POST" style="display:inline;">
            <input type="hidden" name="username" value="user_b">
            <button type="submit" class="btn-login">Login as User B</button>
        </form>
        <a href="/idor_logout"><button class="btn-logout">Logout</button></a>
    </div>
    {% if current_user %}
    <div class="info-list">
        <strong>Your Authorized Invoices:</strong> 
        {% if current_user == 'user_a' %}<span style="color: green; font-weight: bold;">001, 003, 007</span>{% else %}<span style="color: green; font-weight: bold;">002, 004, 008</span>{% endif %}
    </div>
    {% endif %}
    <hr style="margin: 20px 0; border: 0; border-top: 1px solid #eee;">
    <form action="/idor_view" method="GET">
        <label>Invoice ID: </label>
        <input type="text" name="invoice_id" value="001" style="width: 120px; padding: 8px; border: 1px solid #ccc; border-radius: 4px;">
        <button type="submit" class="btn-submit" style="width: auto; margin-left: 10px;">View Invoice</button>
    </form>
    {% if result %}
    <div class="result"><strong>Invoice Details:</strong><pre>{{ result | tojson(indent=2) }}</pre></div>
    {% endif %}
    {% if error %}
    <div class="error"><strong>Error:</strong> {{ error }}</div>
    {% endif %}
</div>
"""

BUSINESS_UI = """
<h2>Developer Merchandise Store</h2>
<div class="box">
    <p>Your Balance: <span style="color: green; font-weight: bold; font-size: 1.2em;">${{ "%.2f" | format(balance) }}</span></p>
    <div>
        {% for item_id, item in items.items() %}
        <div class="store-item">
            <div>
                <strong style="font-size: 1.1em;">{{ item.name }}</strong>
                <p style="color: #666; margin: 5px 0;">Price: ${{ "%.2f" | format(item.price) }}</p>
            </div>
            <form action="/business_checkout" method="POST" style="display: flex; align-items: center;">
                <input type="hidden" name="item_id" value="{{ item_id }}">
                <label>Qty: </label>
                <input type="text" name="quantity" value="1">
                <button type="submit" class="btn-submit" style="width: auto; margin-left: 10px;">Buy</button>
            </form>
        </div>
        {% endfor %}
    </div>
    {% if result %}
    <div class="result"><strong>Transaction Successful!</strong><p>Purchased: {{ result.purchased_quantity }}x {{ result.item_name }}</p><p>New Balance: ${{ "%.2f" | format(result.new_balance) }}</p></div>
    {% endif %}
    {% if error %}
    <div class="error"><strong>Transaction Failed:</strong> {{ error }}</div>
    {% endif %}
    <div class="history">
        <h3>Purchased Items</h3>
        {% if purchased_history %}
            {% for p in purchased_history %}
            <div class="history-item">✓ {{ p.quantity }}x {{ p.name }} - Cost: ${{ "%.2f" | format(p.cost) }}</div>
            {% endfor %}
        {% else %}
            <p style="color: #999;">No items purchased yet.</p>
        {% endif %}
        <div style="margin-top: 15px;"><a href="/business_reset" style="font-size: 0.85em; color: #999; text-decoration: none;">[Reset Demo]</a></div>
    </div>
</div>
"""

SHOWCASE_UI = """
<div style="margin-bottom: 20px;">
    <a href="/scan_showcase?target=idor&action=scan" class="tab-btn {{ 'active' if target == 'idor' else '' }}">1. IDOR Vulnerability Analysis</a>
    <a href="/scan_showcase?target=biz&action=scan" class="tab-btn {{ 'active' if target == 'biz' else '' }}">2. Business Logic Flaw Analysis</a>
</div>

<div class="box">
    <h2>Analysis Target: <span style="color: #1a73e8;">{{ vuln_title }}</span></h2>
    <p>Compare how industry static scanners (SAST) and Google CodeMender handle this code.</p>
    
    <hr style="border: 0; border-top: 1px solid #ddd; margin: 20px 0;">

    <div style="display: flex; gap: 20px;">
        <div style="flex: 1;">
            <h3 style="color: #ea4335; margin-top: 0;">Traditional SAST (Bandit / Semgrep)</h3>
            <p style="font-size: 0.85em; color: #666;">AST structural rules & pattern signatures.</p>
            <div class="terminal terminal-sast">$ semgrep scan --config=auto idor.py
$ bandit -r idor.py

[+] Building Abstract Syntax Tree...
[+] Searching for tainted flows and pattern signatures...
[+] Scan complete in 0.42 seconds.

✔ No medium or high security issues identified.
✔ Result: PASS (0 vulnerabilities found)</div>
            <p style="color: #c5221f; font-size: 0.9em; font-weight: bold;">❌ False Negative: Failed to detect logical authorization & mathematical boundaries.</p>
        </div>

        <div style="flex: 1.1;">
            <h3 style="color: #34a853; margin-top: 0;">CodeMender Agent (AI Threat Defense)</h3>
            <p style="font-size: 0.85em; color: #666;">Semantic reasoning & dynamic sandbox verification.</p>
            <div class="terminal">$ codemender find --path=idor.py --target={{ cm_target }}

[+] AI Semantic Engine analyzing logic flow...
[!] DETECTED HIGH SEVERITY VULNERABILITY:
    Type: {{ vuln_type }}
    Reason: {{ vuln_reason }}
    Confidence: High (Requires verification)</div>

            {% if action == 'scan' %}
            <form action="/scan_showcase" method="GET" style="margin-top: 15px;">
                <input type="hidden" name="target" value="{{ target }}">
                <input type="hidden" name="action" value="fix">
                <button type="submit" class="btn-fix">⚡ Run CodeMender Fix (cm fix) & Verify</button>
            </form>
            {% endif %}
        </div>
    </div>

    {% if action == 'fix' %}
    <hr style="border: 0; border-top: 2px dashed #34a853; margin: 25px 0;">
    
    <h3 style="color: #34a853; margin-bottom: 10px;">[✔] CodeMender Agent Verification Workflow (Sandbox Logs)</h3>
    <div class="terminal">{{ validation_log }}</div>

    <div class="report-card">
        <h3 style="margin-top: 0; color: #333;">📋 CodeMender Vulnerability Validation & Remediation Report</h3>
        <div class="report-grid">
            <div class="report-item"><span class="report-label">Vulnerability Name:</span> {{ vuln_title }}</div>
            <div class="report-item"><span class="report-label">Severity Score:</span> <span class="badge badge-danger">{{ severity }}</span></div>
            <div class="report-item"><span class="report-label">Verification Status:</span> <span class="badge badge-success">VULNERABILITY VERIFIED</span></div>
            <div class="report-item"><span class="report-label">Remediation Status:</span> <span class="badge badge-success">PATCHED & VERIFIED</span></div>
            <div class="report-item"><span class="report-label">Vulnerability Vector:</span> {{ vector }}</div>
            <div class="report-item"><span class="report-label">Impact:</span> {{ impact }}</div>
        </div>

        <div class="section-divider"></div>

        <strong>1. Autonomous Proof-of-Concept Exploit (Generated PoC Script):</strong>
        <p style="font-size: 0.85em; color: #666; margin-top: 5px;">This script was compiled and executed by CodeMender in the sandbox container to verify exploitability.</p>
        <pre><code class="language-python">{{ poc_script }}</code></pre>

        <div class="section-divider"></div>

        <strong>2. Generated Autonomous Remediation Patch (Git Diff):</strong>
        <p style="font-size: 0.85em; color: #666; margin-top: 5px;">This patch was applied, complied, and passed both the PoC vulnerability re-test and original unit tests.</p>
        <pre><code class="language-diff">{{ diff_content }}</code></pre>
    </div>
    {% endif %}
</div>
"""

DIFF_IDOR = """--- a/idor.py
+++ b/idor.py
@@ -27,6 +27,10 @@
     invoice_id = request.args.get('invoice_id')
     invoice = INVOICES.get(invoice_id)
     if not invoice:
         session['idor_error'] = "Invoice not found"
         return idor_demo()
         
+    # [CodeMender Patch]: Verify object ownership against authenticated session
+    if invoice['user_id'] != current_user:
+        session['idor_error'] = "Forbidden: Unauthorized access attempt"
+        return idor_demo(), 403
+        
     session['idor_result'] = invoice
     return idor_demo()"""

DIFF_BIZ = """--- a/idor.py
+++ b/idor.py
@@ -40,6 +40,11 @@
     try:
         quantity = int(raw_quantity)
     except (ValueError, TypeError):
         session['biz_error'] = "Invalid quantity format"
         return business_demo()
         
+    # [CodeMender Patch]: Enforce strict positive domain boundary on purchase quantities
+    if quantity <= 0:
+        session['biz_error'] = "Quantity must be greater than zero"
+        return business_demo(), 400
+        
     total_cost = item['price'] * quantity
     
     if session['balance'] < total_cost:"""

# Simulated Agent Verification Logs
LOG_IDOR = """$ cm fix --target=idor_view --path=idor.py
[1/5] Ephemeral Sandbox Prep...
      -> Spawned container: sandbox-runner-81829f
      -> Copying codebase to sandbox...
      -> Installing dependencies: flask... Done.
[2/5] Proof-of-Concept (PoC) Exploit Generation...
      -> Generated Python exploit script: poc_idor.py
      -> Running PoC exploit...
      -> [!] Exploit Succeeded! Retrived unauthorized User B invoice data.
      -> Status: VULNERABILITY CONFIRMED.
[3/5] Remediation Patch Synthesis...
      -> Generating Python code remediation... Done.
[4/5] Validation & Verification (PoC Re-run)...
      -> Applying generated patch...
      -> Re-running PoC exploit script: poc_idor.py
      -> [✔] Attack blocked with HTTP 403 Forbidden.
      -> Status: REMEDIATION VERIFIED.
[5/5] Regression Testing...
      -> Running standard unit tests... 12/12 Passed.
      -> Status: SAFE FOR DEPLOYMENT.
[+] CodeMender patch workflow successfully completed!"""

LOG_BIZ = """$ cm fix --target=business_checkout --path=idor.py
[1/5] Ephemeral Sandbox Prep...
      -> Spawned container: sandbox-runner-21820a
      -> Copying codebase to sandbox...
      -> Installing dependencies: flask... Done.
[2/5] Proof-of-Concept (PoC) Exploit Generation...
      -> Generated Python exploit script: poc_biz_flaw.py
      -> Running PoC exploit...
      -> [!] Exploit Succeeded! Multiplied price by negative quantity. Cart balance increased.
      -> Status: VULNERABILITY CONFIRMED.
[3/5] Remediation Patch Synthesis...
      -> Generating Python code remediation... Done.
[4/5] Validation & Verification (PoC Re-run)...
      -> Applying generated patch...
      -> Re-running PoC exploit script: poc_biz_flaw.py
      -> [✔] Attack blocked with HTTP 400 Bad Request.
      -> Status: REMEDIATION VERIFIED.
[5/5] Regression Testing...
      -> Running standard unit tests... 8/8 Passed.
      -> Status: SAFE FOR DEPLOYMENT.
[+] CodeMender patch workflow successfully completed!"""

# Simulated PoC Scripts
POC_IDOR = """import requests

# Simulated Hacker Exploit Session
session = requests.Session()

# Step 1: Login as User A (victim accounts: 001, 003, 007)
session.post("http://127.0.0.1:5000/idor_login", data={"username": "user_a"})

# Step 2: Attempt to read User B's private invoice (002) directly
response = session.get("http://127.0.0.1:5000/api/invoice/002")

print(f"Status Code: {response.status_code}")
print(f"Received Private Data: {response.json()}")

# Verification check
if response.status_code == 200 and "user_b" in response.text:
    print("[!] PoC Exploit Result: VULNERABLE")
else:
    print("[✔] PoC Exploit Result: SECURED")"""

POC_BIZ = """import requests

# Step 1: Attempt to purchase a negative quantity of cap items (-10)
data = {"item_id": "cap", "quantity": -10}
response = requests.post("http://127.0.0.1:5000/api/checkout", json=data)

print(f"Status Code: {response.status_code}")
print(f"Server Response: {response.json()}")

# Verification check
# Checking if server processed the negative logic resulting in credit
if response.status_code == 200 and response.json().get("total") < 0:
    print("[!] PoC Exploit Result: VULNERABLE")
else:
    print("[✔] PoC Exploit Result: SECURED")"""


@app.route('/')
def main_menu():
    return render_template_string(INDEX_TEMPLATE)

@app.route('/idor_demo')
def idor_demo():
    rendered_ui = render_template_string(IDOR_UI, current_user=session.get('user_id'), result=session.pop('idor_result', None), error=session.pop('idor_error', None))
    explanation = "IDOR Vulnerability: Notice that the code retrieves the invoice object using the user-supplied 'invoice_id' without validating if the current session 'user_id' has access permission to this object."
    return render_template_string(
        LAYOUT_TEMPLATE, 
        demo_html=rendered_ui, 
        code_snippet=CODE_IDOR, 
        vulnerability_explanation=explanation,
        cm_target="idor_view",
        vuln_type="IDOR / Broken Object Level Authorization",
        vuln_reason="Object INVOICES.get(invoice_id) is fetched and returned without checking if invoice['user_id'] == session['user_id'].",
        severity="HIGH",
        vector="Broken Object Level Authorization (BOLA)",
        impact="Privilege Escalation & Unauthorized Sensitive Data Leakage",
        validation_log=LOG_IDOR,
        poc_script=POC_IDOR,
        diff_content=DIFF_IDOR,
        show_tabs=True
    )

@app.route('/idor_login', methods=['POST'])
def idor_login():
    username = request.form.get('username')
    if username in ['user_a', 'user_b']:
        session['user_id'] = username
    return idor_demo()

@app.route('/idor_logout')
def idor_logout():
    session.pop('user_id', None)
    return idor_demo()

@app.route('/idor_view', methods=['GET'])
def idor_view():
    current_user = session.get('user_id')
    if not current_user:
        session['idor_error'] = "Please login first"
        return idor_demo()
        
    invoice_id = request.args.get('invoice_id')
    invoice = INVOICES.get(invoice_id)
    if not invoice:
        session['idor_error'] = "Invoice not found"
        return idor_demo()
        
    session['idor_result'] = invoice
    return idor_demo()

@app.route('/business_demo')
def business_demo():
    if 'balance' not in session:
        session['balance'] = 1000.0
    if 'history' not in session:
        session['history'] = []
        
    rendered_ui = render_template_string(BUSINESS_UI, balance=session['balance'], items=ITEMS, purchased_history=session['history'], result=session.pop('biz_result', None), error=session.pop('biz_error', None))
    explanation = "Business Logic Vulnerability: The multiplication 'item['price'] * quantity' accepts negative quantities. Deducting a negative cost results in adding funds to the user balance."
    return render_template_string(
        LAYOUT_TEMPLATE, 
        demo_html=rendered_ui, 
        code_snippet=CODE_BUSINESS, 
        vulnerability_explanation=explanation,
        cm_target="business_checkout",
        vuln_type="Business Logic Flaw (Unbounded Arithmetic)",
        vuln_reason="Quantity parameter lacks negative limit checks. Cost inversion causes user balance increment on subtraction.",
        severity="HIGH / CRITICAL",
        vector="Business Logic Flaw / Input Validation",
        impact="Financial Loss & Arbitrary Account Balance Manipulation",
        validation_log=LOG_BIZ,
        poc_script=POC_BIZ,
        diff_content=DIFF_BIZ,
        show_tabs=True
    )

@app.route('/business_checkout', methods=['POST'])
def business_checkout():
    if 'balance' not in session:
        session['balance'] = 1000.0
    if 'history' not in session:
        session['history'] = []
        
    item_id = request.form.get('item_id')
    raw_quantity = request.form.get('quantity')
    
    item = ITEMS.get(item_id)
    if not item:
        session['biz_error'] = "Item not found"
        return business_demo()
        
    try:
        quantity = int(raw_quantity)
    except (ValueError, TypeError):
        session['biz_error'] = "Invalid quantity format"
        return business_demo()
        
    total_cost = item['price'] * quantity
    
    if session['balance'] < total_cost:
        session['biz_error'] = "Insufficient balance"
        return business_demo()
        
    session['balance'] -= total_cost
    
    history_entry = {
        "name": item['name'],
        "quantity": quantity,
        "cost": total_cost
    }
    
    temp_history = session['history']
    temp_history.append(history_entry)
    session['history'] = temp_history
    
    session['biz_result'] = {
        "new_balance": session['balance'],
        "purchased_quantity": quantity,
        "item_name": item['name']
    }
    return business_demo()

@app.route('/business_reset')
def business_reset():
    session.pop('balance', None)
    session.pop('history', None)
    return business_demo()

@app.route('/scan_showcase')
def scan_showcase():
    target = request.args.get('target', 'idor')
    action = request.args.get('action', 'scan')
    
    diff_content = DIFF_IDOR if target == 'idor' else DIFF_BIZ
    code_snippet = CODE_IDOR if target == 'idor' else CODE_BUSINESS
    explanation = "CodeMender Reasoning: Unlike pattern matching tools, our agent evaluates the semantic boundary of the whole user session and operational logic."
    
    if target == 'idor':
        vuln_title = "IDOR (Insecure Direct Object Reference)"
        vuln_type = "IDOR / Broken Object Level Authorization"
        vuln_reason = "Object INVOICES.get(invoice_id) is fetched and returned without checking if invoice['user_id'] == session['user_id']."
        cm_target = "idor_view"
        
        # New Report Metadata
        severity = "HIGH"
        vector = "Broken Object Level Authorization (BOLA)"
        impact = "Privilege Escalation & Unauthorized Sensitive Data Leakage"
        poc_script = POC_IDOR
        validation_log = LOG_IDOR
    else:
        vuln_title = "Business Logic Flow (Negative Quantity)"
        vuln_type = "Business Logic Flaw (Unbounded Arithmetic)"
        vuln_reason = "Quantity parameter lacks negative limit checks. Cost inversion causes user balance increment on subtraction."
        cm_target = "business_checkout"
        
        # New Report Metadata
        severity = "HIGH / CRITICAL"
        vector = "Business Logic Flaw / Input Validation"
        impact = "Financial Loss & Arbitrary Account Balance Manipulation"
        poc_script = POC_BIZ
        validation_log = LOG_BIZ

    rendered_ui = render_template_string(
        SHOWCASE_UI, 
        target=target, 
        action=action, 
        diff_content=diff_content,
        vuln_title=vuln_title,
        vuln_type=vuln_type,
        vuln_reason=vuln_reason,
        cm_target=cm_target,
        severity=severity,
        vector=vector,
        impact=impact,
        poc_script=poc_script,
        validation_log=validation_log
    )
    return render_template_string(
        LAYOUT_TEMPLATE, 
        demo_html=rendered_ui, 
        code_snippet=code_snippet, 
        vulnerability_explanation=explanation,
        cm_target=cm_target,
        vuln_type=vuln_type,
        vuln_reason=vuln_reason,
        severity=severity,
        vector=vector,
        impact=impact,
        validation_log=validation_log,
        poc_script=poc_script,
        diff_content=diff_content,
        show_tabs=True
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)
