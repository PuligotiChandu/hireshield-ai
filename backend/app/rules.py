import re

RULES = [
    {
        "id": "HS-001", "name": "Upfront recruitment fee",
        "severity": "high", "points": 35,
        "patterns": [
            r"\b(registration|application|processing|interview|placement)\s+fee\b",
            r"\bpay\s+(?:a\s+)?(?:fee|amount|money)\b",
            r"\bpayment\s+(?:before|prior to)\s+(?:joining|selection|interview)\b",
            r"\bjoining\s+fee\b"
        ],
        "explanation": "The message appears to request money as a condition of recruitment."
    },
    {
        "id": "HS-002", "name": "Security deposit or joining-kit payment",
        "severity": "high", "points": 30,
        "patterns": [
            r"\bsecurity\s+(?:deposit|money|fee)\b",
            r"\bjoining\s+kit\b",
            r"\btraining\s+fee\b"
        ],
        "explanation": "A deposit, joining-kit charge or pre-employment training fee is mentioned."
    },
    {
        "id": "HS-003", "name": "Sensitive credential or financial-data request",
        "severity": "critical", "points": 40,
        "patterns": [
            r"\b(?:share|send|provide)\b.{0,45}\b(?:otp|password|pin|cvv|bank account|card number)\b",
            r"\b(?:aadhaar|aadhar)\b.{0,45}\b(?:send|share|provide|upload)\b",
            r"\b(?:send|share|provide|upload)\b.{0,45}\b(?:aadhaar|aadhar|bank details|card details)\b"
        ],
        "explanation": "The message appears to request sensitive identity, account or authentication information."
    },
    {
        "id": "HS-004", "name": "Urgency or pressure tactic",
        "severity": "medium", "points": 15,
        "patterns": [
            r"\b(immediately|urgent|within \d+\s*(?:minutes?|hours?)|last chance|act now|today only)\b",
            r"\b(pay|transfer|send)\b.{0,50}\b(now|immediately|urgently)\b"
        ],
        "explanation": "Urgency or pressure language may discourage independent verification."
    },
    {
        "id": "HS-005", "name": "Recruitment-related wallet/payment request",
        "severity": "high", "points": 25,
        "patterns": [
            r"\b(?:upi|google pay|gpay|phonepe|paytm)\b.{0,70}\b(?:pay|payment|transfer|fee|deposit)\b",
            r"\b(?:pay|payment|transfer|fee|deposit)\b.{0,70}\b(?:upi|google pay|gpay|phonepe|paytm)\b"
        ],
        "explanation": "A digital wallet or payment channel appears in a recruitment payment context."
    },
    {
        "id": "HS-006", "name": "Unusually attractive or guaranteed offer",
        "severity": "medium", "points": 12,
        "patterns": [
            r"\b(100\s*%\s*guaranteed|guaranteed\s+selection|no interview required|instant job)\b",
            r"\btoo good to be true\b"
        ],
        "explanation": "The message makes an unusually strong promise that should be independently checked."
    },
    {
        "id": "HS-007", "name": "External or shortened link needs verification",
        "severity": "low", "points": 8,
        "patterns": [
            r"https?://\S+",
            r"\b(bit\.ly|tinyurl\.com|t\.co|cutt\.ly)/?\S*"
        ],
        "explanation": "A link is present. Its destination and legitimacy have not been verified by this tool."
    },
    {
        "id": "HS-008", "name": "Possible recruiter/company impersonation language",
        "severity": "medium", "points": 12,
        "patterns": [
            r"\b(official hr|company hr|recruitment department|hiring manager)\b.{0,70}\b(whatsapp|telegram|personal number)\b",
            r"\b(verify|confirm)\b.{0,50}\b(voice call|video call|whatsapp call)\b"
        ],
        "explanation": "The message uses identity or communication claims that merit independent confirmation."
    },
]

def analyze_rules(text: str):
    findings = []
    for rule in RULES:
        matches = []
        for pattern in rule["patterns"]:
            for match in re.finditer(pattern, text, flags=re.IGNORECASE):
                evidence = match.group(0).strip()
                if evidence and evidence not in matches:
                    matches.append(evidence)
        if matches:
            findings.append({
                "rule_id": rule["id"],
                "name": rule["name"],
                "severity": rule["severity"],
                "points": rule["points"],
                "evidence": matches[:3],
                "explanation": rule["explanation"]
            })

    # Sum once per rule and cap at 100; this is a heuristic score, not a probability.
    score = min(100, sum(item["points"] for item in findings))
    if any(x["severity"] == "critical" for x in findings) or score >= 60:
        level = "high"
    elif score >= 20:
        level = "caution"
    else:
        level = "low"

    recommendations = []
    if any(x["rule_id"] in ("HS-001", "HS-002", "HS-005") for x in findings):
        recommendations.append("Do not pay recruitment-related fees or deposits before independently verifying the employer.")
    if any(x["rule_id"] == "HS-003" for x in findings):
        recommendations.append("Do not share OTPs, passwords, PINs, CVVs or sensitive financial information.")
    if any(x["rule_id"] in ("HS-004", "HS-006", "HS-008") for x in findings):
        recommendations.append("Pause and verify the offer using contact details found independently on the employer's official website.")
    if any(x["rule_id"] == "HS-007" for x in findings):
        recommendations.append("Do not open an unexpected link until you have checked its destination and confirmed it independently.")
    if not recommendations:
        recommendations.append("No strong indicator was detected by these rules. This does not establish that the offer is legitimate; verify the employer independently.")

    return {
        "risk_score": score,
        "risk_level": level,
        "verdict": {
            "high": "Multiple or critical warning indicators detected",
            "caution": "Some warning indicators detected",
            "low": "Few indicators detected by this screening"
        }[level],
        "signals": findings,
        "recommendations": recommendations,
        "disclaimer": "Screening result only—not proof of fraud, identity verification, or a guarantee of safety."
    }
