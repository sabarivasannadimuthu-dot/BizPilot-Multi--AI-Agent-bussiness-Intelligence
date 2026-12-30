"""8 fictional policy PDFs, 40 pages each. Pages are built from rules plus worked cases."""
import random, pymupdf
random.seed(7)
DOCS={
"Business_Operations_Policy":("daily operations","Operations Manager",["Opening checks","Shift handover","Supplier contact","Customer complaints","Equipment care","Incident logging","Stock receiving","Business continuity"]),
"Invoice_Processing_SOP":("invoice handling","Finance Lead",["Invoice capture","Mandatory fields","Total verification","Duplicate detection","Vendor matching","Approval routing","Payment holds","Archiving"]),
"Expense_Management_Policy":("expense claims","Finance Lead",["Travel","Marketing","Utilities","Office supplies","Rent","Receipts","Unusual spending","Month-end review"]),
"Inventory_Management_SOP":("stock control","Store Manager",["Reorder levels","Cycle counts","Low-stock alerts","Overstock","Damaged goods","Supplier lead time","Purchase orders","Stock valuation"]),
"Sales_Reporting_Guidelines":("sales reporting","Sales Manager",["Order recording","Discounts","Returns","Regional reporting","Top products","Declining categories","Revenue checks","Period comparison"]),
"Financial_Control_and_Approval_Policy":("financial controls","Admin",["Approval limits","Segregation of duties","Vendor changes","Payment initiation","Record changes","Data export","Audit trail","Exceptions"]),
"Data_Privacy_and_Access_Control_Policy":("data protection","Data Owner",["Admin role","Manager role","Analyst role","Viewer role","Password handling","Data export","Retention","Breach response"]),
"Business_Reporting_and_KPI_Guidelines":("KPI reporting","Business Analyst",["Revenue KPI","Expense KPI","Order count","Inventory value","Outstanding invoices","Weekly report","Monthly report","Evidence standards"])}
STAGES=[("Purpose and scope","Record what is covered, who is responsible and which records are needed."),
("Standard procedure","Enter the record, check it against source evidence, then sign off with initials and date."),
("Limits and approval","Up to the limit the Manager approves; above it both Manager and Admin approve."),
("Escalation","Unresolved items go to the owner after 2 working days and to the Admin after 5."),
("Worked example","Compare the amount with the limit, note the evidence and record the decision.")]
for name,(area,owner,topics) in DOCS.items():
    pdf=pymupdf.open(); page_no=0
    for t,topic in enumerate(topics,1):
        limit=random.randrange(5,60)*1000
        for s,(stage,rule) in enumerate(STAGES,1):
            page_no+=1; amt=random.randrange(1,90)*1000; days=random.randint(1,12); ref=f"{name[:3].upper()}-{t}{s}-{random.randint(100,999)}"
            route="Manager and Admin approval" if amt>limit else "Manager approval"
            late="escalate to the Admin" if days>5 else f"escalate to the {owner}" if days>2 else "keep with the assignee"
            body=f"""FICTIONAL DEMONSTRATION DOCUMENT - NOT AN ACTUAL COMPANY POLICY
{name.replace('_',' ')} | Version 1.0 | Owner: {owner}

{t}. {topic}
{t}.{s} {stage}

Policy: For {topic.lower()} within {area}: {rule}

The approval limit for {topic.lower()} is INR {limit:,}.

Case {ref}: An item worth INR {amt:,} has been open for {days} working day(s).
Required approval: {route}. Follow-up: {late}.

Checklist for {topic.lower()}
- Reference {ref} is recorded with its supporting evidence.
- The amount was compared with the INR {limit:,} limit.
- The person entering the item is not its only approver.
- Sensitive actions wait for explicit human approval.

Page {page_no} of 40"""
            assert pdf.new_page().insert_textbox((55,55,540,790),body,fontsize=11,lineheight=1.4)>=0
    pdf.save(f"data/knowledge_base/{name}.pdf"); print(name,len(pdf))
open("data/knowledge_base/README.md","w").write("All documents are synthetic and fictional. Pages follow a template with generated cases.\n")
