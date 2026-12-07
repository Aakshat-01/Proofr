"""
Outreach — Cold Email Tool for Indian Startups
A minimal single-file Streamlit app to match your background against 35 Indian startup
founders, draft personalised cold emails using deterministic templates, and track outreach.

Run locally:
    streamlit run app.py
"""

# ==============================================================================
# 1. IMPORTS + PAGE CONFIG
# ==============================================================================
from datetime import date
from email.message import EmailMessage
import html
import io
import json
import re
import smtplib

import streamlit as st

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

st.set_page_config(
    page_title="Outreach — Cold Email Tool for Indian Startups",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==============================================================================
# 2. CUSTOM CSS (ANIMATIONS + STYLING)
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        color: #111111;
    }

    .stApp {
        background-color: #FFFFFF;
    }

    section[data-testid="stSidebar"] {
        background-color: #FAFAFA;
        border-right: 1px solid #E5E7EB;
    }

    .main .block-container {
        max-width: 920px;
        padding-top: 2rem;
        padding-bottom: 3rem;
        animation: fadeIn 0.4s ease-out;
    }

    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(4px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    h1, h2, h3 {
        color: #111111;
        font-weight: 600;
        letter-spacing: -0.02em;
    }

    h1 {
        font-size: 1.5rem !important;
        margin-bottom: 0.25rem !important;
    }

    h2 {
        font-size: 1.125rem !important;
        margin-top: 1.25rem !important;
        margin-bottom: 0.5rem !important;
    }

    h3 {
        font-size: 0.95rem !important;
    }

    p, li, label, .stMarkdown {
        color: #111111;
        font-size: 0.9rem;
    }

    .muted {
        color: #6B7280;
        font-size: 0.85rem;
    }

    .page-subtitle {
        color: #6B7280;
        font-size: 0.9rem;
        margin-bottom: 1.5rem;
    }

    .outreach-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 8px;
        padding: 1.1rem 1.25rem;
        margin-bottom: 0.75rem;
        transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    }

    .outreach-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(17, 17, 17, 0.05);
        border-color: #D1D5DB;
    }

    .static-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 8px;
        padding: 1.1rem 1.25rem;
        margin-bottom: 1rem;
    }

    .metric-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 8px;
        padding: 0.9rem 1rem;
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }

    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(17, 17, 17, 0.05);
    }

    .metric-label {
        color: #6B7280;
        font-size: 0.78rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    .metric-value {
        color: #111111;
        font-size: 1.45rem;
        font-weight: 600;
        margin-top: 0.25rem;
    }

    .score-badge {
        color: #0F766E;
        font-weight: 600;
        font-size: 0.95rem;
    }

    .progress-track {
        width: 100%;
        height: 5px;
        background-color: #E5E7EB;
        border-radius: 999px;
        overflow: hidden;
        margin: 0.45rem 0 0.65rem 0;
    }

    .progress-fill {
        height: 100%;
        background-color: #0F766E;
        border-radius: 999px;
    }

    .tag-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.35rem;
        margin-top: 0.35rem;
        margin-bottom: 0.5rem;
    }

    .tag-pill {
        display: inline-block;
        background-color: #FFFFFF;
        color: #374151;
        border: 1px solid #E5E7EB;
        border-radius: 6px;
        padding: 0.15rem 0.55rem;
        font-size: 0.78rem;
        font-weight: 500;
    }

    .tag-pill-accent {
        display: inline-block;
        background-color: #F0FDFA;
        color: #0F766E;
        border: 1px solid #CCFBF1;
        border-radius: 6px;
        padding: 0.15rem 0.55rem;
        font-size: 0.78rem;
        font-weight: 500;
    }

    .stButton > button {
        border-radius: 8px;
        font-size: 0.85rem;
        font-weight: 500;
        padding: 0.4rem 0.9rem;
        border: 1px solid #E5E7EB;
        background-color: #FFFFFF;
        color: #111111;
        transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease, transform 0.15s ease;
    }

    .stButton > button:hover {
        border-color: #D1D5DB;
        background-color: #F9FAFB;
        color: #111111;
    }

    .stButton > button[kind="primary"] {
        background-color: #0F766E;
        border-color: #0F766E;
        color: #FFFFFF;
    }

    .stButton > button[kind="primary"]:hover {
        background-color: #0D645D;
        border-color: #0D645D;
        color: #FFFFFF;
    }

    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
        border-radius: 8px !important;
        border-color: #E5E7EB !important;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #0F766E !important;
        border-bottom-color: #0F766E !important;
    }

    div[data-testid="stSidebar"] .stRadio label {
        font-size: 0.88rem;
        padding: 0.2rem 0;
    }

    .divider {
        border-top: 1px solid #E5E7EB;
        margin: 1.25rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# 3. DATABASE - HARDCODED PYTHON LIST (35 INDIAN STARTUPS)
# ==============================================================================
SECTORS = [
    "Fintech",
    "HealthTech",
    "EdTech",
    "SaaS",
    "D2C",
    "AI",
    "Logistics",
    "Agritech",
]

MASTER_SKILLS = [
    "Python",
    "React",
    "JavaScript",
    "TypeScript",
    "SQL",
    "FastAPI",
    "Streamlit",
    "Machine Learning",
    "Data Analysis",
    "Node.js",
    "Go",
    "Java",
    "C++",
    "PostgreSQL",
    "MongoDB",
    "Redis",
    "Docker",
    "Kubernetes",
    "AWS",
    "GCP",
    "Next.js",
    "Django",
    "Flask",
    "GraphQL",
    "PyTorch",
    "TensorFlow",
    "Pandas",
    "Git",
    "REST APIs",
    "Product Management",
    "UI/UX",
]

STARTUPS_DB = [
    {
        "name": "Nithin Kamath",
        "role": "Co-founder & CEO",
        "company": "Zerodha",
        "sector": "Fintech",
        "location": "Bangalore",
        "stage": "Bootstrapped",
        "company_size": "1000+",
        "website": "https://zerodha.com",
        "about": "India's largest retail stockbroker building clean, low-cost investing infrastructure.",
        "tech_stack": ["Go", "Python", "PostgreSQL", "Vue.js", "Kubernetes"],
        "hiring_focus": ["Systems Engineering", "Backend Engineering", "Data Analysis", "Open Source"],
        "interests": ["Fintech", "Retail Investing", "Financial Literacy", "Low-Latency Systems"],
        "email_pattern": "firstname@zerodha.com (pattern)",
    },
    {
        "name": "Harshil Mathur",
        "role": "Co-founder & CEO",
        "company": "Razorpay",
        "sector": "Fintech",
        "location": "Bangalore",
        "stage": "Late Stage",
        "company_size": "2000+",
        "website": "https://razorpay.com",
        "about": "Full-stack payments and business banking platform powering Indian online commerce.",
        "tech_stack": ["Go", "PHP", "Python", "React", "AWS", "Kubernetes"],
        "hiring_focus": ["Backend Engineering", "Distributed Systems", "Frontend Engineering", "Security"],
        "interests": ["Fintech", "Payments", "Developer APIs", "B2B Banking"],
        "email_pattern": "firstname@razorpay.com (pattern)",
    },
    {
        "name": "Kunal Shah",
        "role": "Founder & CEO",
        "company": "CRED",
        "sector": "Fintech",
        "location": "Bangalore",
        "stage": "Late Stage",
        "company_size": "1000+",
        "website": "https://cred.club",
        "about": "Members-only credit card payments and financial rewards ecosystem.",
        "tech_stack": ["Java", "Go", "Python", "React", "AWS", "Kafka"],
        "hiring_focus": ["Product Engineering", "Design Systems", "Data Science", "Backend Engineering"],
        "interests": ["Fintech", "Consumer Psychology", "UI/UX", "Credit Infrastructure"],
        "email_pattern": "firstname@cred.club (pattern)",
    },
    {
        "name": "Lalit Keshre",
        "role": "Co-founder & CEO",
        "company": "Groww",
        "sector": "Fintech",
        "location": "Bangalore",
        "stage": "Late Stage",
        "company_size": "1000+",
        "website": "https://groww.in",
        "about": "Direct mutual fund and equity investing platform designed for first-time Indian investors.",
        "tech_stack": ["Java", "Spring Boot", "React", "Python", "PostgreSQL", "GCP"],
        "hiring_focus": ["Full Stack", "Mobile Engineering", "Data Engineering", "Product Management"],
        "interests": ["Fintech", "Wealth Management", "Financial Inclusion", "Consumer Product"],
        "email_pattern": "firstname@groww.in (pattern)",
    },
    {
        "name": "Vidit Aatrey",
        "role": "Co-founder & CEO",
        "company": "Meesho",
        "sector": "D2C",
        "location": "Bangalore",
        "stage": "Late Stage",
        "company_size": "2000+",
        "website": "https://meesho.com",
        "about": "Zero-commission e-commerce marketplace serving value-conscious shoppers across Bharat.",
        "tech_stack": ["Java", "Python", "React", "Machine Learning", "SQL", "AWS"],
        "hiring_focus": ["Machine Learning", "Recommendation Systems", "Backend Engineering", "Data Analysis"],
        "interests": ["D2C", "Social Commerce", "Machine Learning", "Supply Chain"],
        "email_pattern": "firstname@meesho.com (pattern)",
    },
    {
        "name": "Aadit Palicha",
        "role": "Co-founder & CEO",
        "company": "Zepto",
        "sector": "Logistics",
        "location": "Mumbai",
        "stage": "Late Stage",
        "company_size": "2000+",
        "website": "https://zeptonow.com",
        "about": "10-minute quick-commerce delivery network powered by hyperlocal dark stores.",
        "tech_stack": ["Python", "Go", "React", "TypeScript", "PostgreSQL", "Kubernetes"],
        "hiring_focus": ["Supply Chain Tech", "Routing Optimization", "Backend Engineering", "Data Analysis"],
        "interests": ["Logistics", "Quick Commerce", "Operations Research", "Real-Time Systems"],
        "email_pattern": "firstname@zeptonow.com (pattern)",
    },
    {
        "name": "Albinder Dhindsa",
        "role": "Founder & CEO",
        "company": "Blinkit",
        "sector": "Logistics",
        "location": "Gurugram",
        "stage": "Public",
        "company_size": "2000+",
        "website": "https://blinkit.com",
        "about": "Instant grocery and essentials delivery platform operating dense urban dark stores.",
        "tech_stack": ["Python", "Go", "React", "PostgreSQL", "Redis", "AWS"],
        "hiring_focus": ["Inventory Forecasting", "Backend Engineering", "Mobile Engineering", "Data Science"],
        "interests": ["Logistics", "Quick Commerce", "Demand Forecasting", "Hyperlocal Delivery"],
        "email_pattern": "firstname@blinkit.com (pattern)",
    },
    {
        "name": "Sriharsha Majety",
        "role": "Co-founder & CEO",
        "company": "Swiggy",
        "sector": "Logistics",
        "location": "Bangalore",
        "stage": "Public",
        "company_size": "5000+",
        "website": "https://swiggy.com",
        "about": "On-demand food delivery, Instamart quick commerce, and urban logistics platform.",
        "tech_stack": ["Go", "Java", "Python", "Machine Learning", "React", "AWS"],
        "hiring_focus": ["Applied ML", "Dispatch Algorithms", "Distributed Systems", "Data Engineering"],
        "interests": ["Logistics", "Machine Learning", "Marketplace Economics", "Urban Mobility"],
        "email_pattern": "firstname@swiggy.in (pattern)",
    },
    {
        "name": "Deepinder Goyal",
        "role": "Founder & CEO",
        "company": "Zomato",
        "sector": "Logistics",
        "location": "Gurugram",
        "stage": "Public",
        "company_size": "5000+",
        "website": "https://zomato.com",
        "about": "Food discovery, restaurant supply, and hyperlocal delivery network across India.",
        "tech_stack": ["Go", "Python", "Node.js", "React", "SQL", "AWS"],
        "hiring_focus": ["Product Engineering", "Machine Learning", "Data Analysis", "Backend Engineering"],
        "interests": ["Logistics", "FoodTech", "High-Scale Systems", "Consumer Apps"],
        "email_pattern": "firstname@zomato.com (pattern)",
    },
    {
        "name": "Sameer Nigam",
        "role": "Co-founder & CEO",
        "company": "PhonePe",
        "sector": "Fintech",
        "location": "Bangalore",
        "stage": "Late Stage",
        "company_size": "5000+",
        "website": "https://phonepe.com",
        "about": "India's largest UPI digital payments, insurance, and financial services app.",
        "tech_stack": ["Java", "Go", "Python", "React", "Kafka", "Kubernetes"],
        "hiring_focus": ["High-Throughput Systems", "Site Reliability", "Data Engineering", "Security"],
        "interests": ["Fintech", "UPI Infrastructure", "Digital Inclusion", "Distributed Systems"],
        "email_pattern": "firstname@phonepe.com (pattern)",
    },
    {
        "name": "Vijay Shekhar Sharma",
        "role": "Founder & CEO",
        "company": "Paytm",
        "sector": "Fintech",
        "location": "Noida",
        "stage": "Public",
        "company_size": "5000+",
        "website": "https://paytm.com",
        "about": "Digital payments, merchant soundboxes, and financial services ecosystem.",
        "tech_stack": ["Java", "Node.js", "Python", "React", "SQL", "AWS"],
        "hiring_focus": ["Payments Engineering", "Risk Analytics", "Backend Engineering", "Product Management"],
        "interests": ["Fintech", "Merchant Commerce", "Mobile Payments", "Credit Risk"],
        "email_pattern": "firstname@paytm.com (pattern)",
    },
    {
        "name": "Gaurav Munjal",
        "role": "Co-founder & CEO",
        "company": "Unacademy",
        "sector": "EdTech",
        "location": "Bangalore",
        "stage": "Late Stage",
        "company_size": "2000+",
        "website": "https://unacademy.com",
        "about": "Online test preparation and live learning platform for competitive exams.",
        "tech_stack": ["Python", "Django", "React", "TypeScript", "PostgreSQL", "AWS"],
        "hiring_focus": ["Full Stack", "Video Streaming", "Product Management", "Data Analysis"],
        "interests": ["EdTech", "Accessible Education", "Live Learning", "Creator Economy"],
        "email_pattern": "firstname@unacademy.com (pattern)",
    },
    {
        "name": "Mayank Kumar",
        "role": "Co-founder & MD",
        "company": "upGrad",
        "sector": "EdTech",
        "location": "Mumbai",
        "stage": "Late Stage",
        "company_size": "2000+",
        "website": "https://upgrad.com",
        "about": "Higher education and career upskilling platform for working professionals and graduates.",
        "tech_stack": ["Node.js", "React", "Python", "SQL", "MongoDB", "AWS"],
        "hiring_focus": ["Full Stack", "Learning Analytics", "AI Tutors", "Product Engineering"],
        "interests": ["EdTech", "Career Mobility", "AI in Education", "Enterprise Upskilling"],
        "email_pattern": "firstname@upgrad.com (pattern)",
    },
    {
        "name": "Alakh Pandey",
        "role": "Founder & CEO",
        "company": "PhysicsWallah",
        "sector": "EdTech",
        "location": "Noida",
        "stage": "Growth",
        "company_size": "2000+",
        "website": "https://pw.live",
        "about": "Affordable hybrid and online learning platform for JEE, NEET, and upskilling.",
        "tech_stack": ["Node.js", "React", "Python", "MongoDB", "AWS", "Flutter"],
        "hiring_focus": ["Backend Engineering", "Frontend Engineering", "Data Analysis", "AI Doubts Solver"],
        "interests": ["EdTech", "Affordable Education", "Bharat Students", "Adaptive Learning"],
        "email_pattern": "firstname@pw.live (pattern)",
    },
    {
        "name": "Mukesh Bansal",
        "role": "Co-founder & CEO",
        "company": "Cult.fit",
        "sector": "HealthTech",
        "location": "Bangalore",
        "stage": "Late Stage",
        "company_size": "1000+",
        "website": "https://cult.fit",
        "about": "Connected fitness, nutrition, and preventive wellness platform across India.",
        "tech_stack": ["Java", "Python", "React", "Node.js", "PostgreSQL", "AWS"],
        "hiring_focus": ["Mobile Engineering", "Computer Vision", "Data Analysis", "Backend Engineering"],
        "interests": ["HealthTech", "Preventive Care", "Fitness Hardware", "Habit Building"],
        "email_pattern": "firstname@curefit.com (pattern)",
    },
    {
        "name": "Shashank ND",
        "role": "Co-founder & CEO",
        "company": "Practo",
        "sector": "HealthTech",
        "location": "Bangalore",
        "stage": "Growth",
        "company_size": "500-2000",
        "website": "https://practo.com",
        "about": "Digital healthcare platform connecting patients with doctors, diagnostics, and EHRs.",
        "tech_stack": ["Python", "Django", "React", "JavaScript", "PostgreSQL", "AWS"],
        "hiring_focus": ["Backend Engineering", "Healthcare AI", "Full Stack", "Data Science"],
        "interests": ["HealthTech", "Clinical Workflows", "Telemedicine", "Medical Data"],
        "email_pattern": "firstname@practo.com (pattern)",
    },
    {
        "name": "Siddharth Shah",
        "role": "Co-founder & CEO",
        "company": "PharmEasy",
        "sector": "HealthTech",
        "location": "Mumbai",
        "stage": "Late Stage",
        "company_size": "2000+",
        "website": "https://pharmeasy.in",
        "about": "Online pharmacy, diagnostics, and healthcare supply chain platform.",
        "tech_stack": ["Java", "Node.js", "React", "Python", "SQL", "AWS"],
        "hiring_focus": ["Supply Chain Systems", "Data Analysis", "Backend Engineering", "Product Management"],
        "interests": ["HealthTech", "Pharmacy Supply Chain", "Diagnostics", "Patient Access"],
        "email_pattern": "firstname@pharmeasy.in (pattern)",
    },
    {
        "name": "Falguni Nayar",
        "role": "Founder & CEO",
        "company": "Nykaa",
        "sector": "D2C",
        "location": "Mumbai",
        "stage": "Public",
        "company_size": "2000+",
        "website": "https://nykaa.com",
        "about": "Omnichannel beauty, wellness, and fashion retail platform with in-house brands.",
        "tech_stack": ["Java", "Python", "React", "Next.js", "SQL", "AWS"],
        "hiring_focus": ["Personalization", "Frontend Engineering", "Data Analysis", "E-commerce Platform"],
        "interests": ["D2C", "Omnichannel Retail", "Personalization", "Brand Building"],
        "email_pattern": "firstname@nykaa.com (pattern)",
    },
    {
        "name": "Varun Alagh",
        "role": "Co-founder & CEO",
        "company": "Mamaearth",
        "sector": "D2C",
        "location": "Gurugram",
        "stage": "Public",
        "company_size": "1000+",
        "website": "https://mamaearth.in",
        "about": "Digital-first personal care house of brands built for modern Indian households.",
        "tech_stack": ["Node.js", "React", "Python", "SQL", "Shopify", "AWS"],
        "hiring_focus": ["D2C Growth Analytics", "Data Analysis", "Full Stack", "Product Management"],
        "interests": ["D2C", "Consumer Brands", "Retention Analytics", "Omnichannel Distribution"],
        "email_pattern": "firstname@mamaearth.in (pattern)",
    },
    {
        "name": "Sameer Mehta",
        "role": "Co-founder & CEO",
        "company": "boAt",
        "sector": "D2C",
        "location": "Mumbai",
        "stage": "Growth",
        "company_size": "500-2000",
        "website": "https://boat-lifestyle.com",
        "about": "Consumer audio and wearables brand designing connected hardware for young India.",
        "tech_stack": ["Python", "C++", "React", "Node.js", "SQL", "AWS"],
        "hiring_focus": ["IoT Firmware", "Data Analysis", "E-commerce Tech", "Supply Chain Analytics"],
        "interests": ["D2C", "Consumer Hardware", "Audio Tech", "Youth Brands"],
        "email_pattern": "firstname@imaginemarketingindia.com (pattern)",
    },
    {
        "name": "Bhavish Aggarwal",
        "role": "Co-founder & CEO",
        "company": "Ola",
        "sector": "AI",
        "location": "Bangalore",
        "stage": "Late Stage",
        "company_size": "2000+",
        "website": "https://olacabs.com",
        "about": "Building ride-hailing, electric mobility, and Krutrim Indian foundation AI models.",
        "tech_stack": ["Python", "PyTorch", "C++", "Go", "Kubernetes", "AWS"],
        "hiring_focus": ["Machine Learning", "LLM Infrastructure", "Robotics", "Backend Engineering"],
        "interests": ["AI", "Indian LLMs", "Electric Mobility", "Deep Tech"],
        "email_pattern": "firstname@olacabs.com (pattern)",
    },
    {
        "name": "Aravind Sanka",
        "role": "Co-founder & CEO",
        "company": "Rapido",
        "sector": "Logistics",
        "location": "Bangalore",
        "stage": "Growth",
        "company_size": "1000+",
        "website": "https://rapido.bike",
        "about": "Bike-taxi, auto, and last-mile urban mobility marketplace across tier-1 and tier-2 cities.",
        "tech_stack": ["Go", "Python", "React", "PostgreSQL", "Redis", "GCP"],
        "hiring_focus": ["Pricing Algorithms", "Geospatial Systems", "Backend Engineering", "Data Science"],
        "interests": ["Logistics", "Urban Commute", "Geospatial ML", "Marketplace Liquidity"],
        "email_pattern": "firstname@rapido.bike (pattern)",
    },
    {
        "name": "Pranav Goel",
        "role": "Co-founder & CEO",
        "company": "Porter",
        "sector": "Logistics",
        "location": "Bangalore",
        "stage": "Growth",
        "company_size": "1000+",
        "website": "https://porter.in",
        "about": "Intra-city logistics marketplace connecting businesses with mini-trucks and two-wheelers.",
        "tech_stack": ["Java", "Python", "React", "PostgreSQL", "Kafka", "AWS"],
        "hiring_focus": ["Fleet Matching", "Data Analysis", "Backend Engineering", "Product Management"],
        "interests": ["Logistics", "SMB Logistics", "Route Optimization", "Marketplace Ops"],
        "email_pattern": "firstname@porter.in (pattern)",
    },
    {
        "name": "Abhiraj Singh Bhal",
        "role": "Co-founder & CEO",
        "company": "Urban Company",
        "sector": "D2C",
        "location": "Gurugram",
        "stage": "Late Stage",
        "company_size": "1000+",
        "website": "https://urbancompany.com",
        "about": "Tech-enabled home services and wellness marketplace across India and UAE.",
        "tech_stack": ["Node.js", "TypeScript", "React", "Python", "SQL", "AWS"],
        "hiring_focus": ["Full Stack", "Matching Algorithms", "Data Science", "Product Engineering"],
        "interests": ["D2C", "Service Marketplaces", "Gig Economy", "Quality Standardization"],
        "email_pattern": "firstname@urbancompany.com (pattern)",
    },
    {
        "name": "Girish Mathrubootham",
        "role": "Founder",
        "company": "Freshworks",
        "sector": "SaaS",
        "location": "Chennai",
        "stage": "Public",
        "company_size": "5000+",
        "website": "https://freshworks.com",
        "about": "Global cloud SaaS suite for customer support, IT service management, and CRM.",
        "tech_stack": ["Ruby", "Java", "Python", "React", "Ember.js", "AWS"],
        "hiring_focus": ["Cloud SaaS", "AI Copilots", "Frontend Engineering", "Platform Security"],
        "interests": ["SaaS", "Global B2B", "Customer Experience", "AI Workflows"],
        "email_pattern": "firstname@freshworks.com (pattern)",
    },
    {
        "name": "Sridhar Vembu",
        "role": "Co-founder",
        "company": "Zoho",
        "sector": "SaaS",
        "location": "Chennai",
        "stage": "Bootstrapped",
        "company_size": "5000+",
        "website": "https://zoho.com",
        "about": "Bootstrapped global SaaS powerhouse building 55+ integrated business applications.",
        "tech_stack": ["Java", "C++", "Python", "JavaScript", "PostgreSQL", "REST APIs"],
        "hiring_focus": ["Systems Programming", "Compiler & DB Internals", "Full Stack", "Applied AI"],
        "interests": ["SaaS", "Bootstrapping", "Rural Tech Talent", "Deep Engineering"],
        "email_pattern": "firstname@zohocorp.com (pattern)",
    },
    {
        "name": "Krish Subramanian",
        "role": "Co-founder & CEO",
        "company": "Chargebee",
        "sector": "SaaS",
        "location": "Chennai",
        "stage": "Late Stage",
        "company_size": "1000+",
        "website": "https://chargebee.com",
        "about": "Subscription billing and revenue growth management SaaS for global software companies.",
        "tech_stack": ["Java", "Go", "TypeScript", "React", "PostgreSQL", "AWS"],
        "hiring_focus": ["Backend Engineering", "Billing Reliability", "Data Engineering", "Developer Experience"],
        "interests": ["SaaS", "Subscription Economy", "FinOps", "Enterprise APIs"],
        "email_pattern": "firstname@chargebee.com (pattern)",
    },
    {
        "name": "Ritesh Arora",
        "role": "Co-founder & CEO",
        "company": "BrowserStack",
        "sector": "SaaS",
        "location": "Mumbai",
        "stage": "Late Stage",
        "company_size": "1000+",
        "website": "https://browserstack.com",
        "about": "Cloud web and mobile testing infrastructure used by engineering teams worldwide.",
        "tech_stack": ["Ruby", "Node.js", "Go", "Python", "React", "Docker"],
        "hiring_focus": ["Cloud Infrastructure", "Virtualization", "Developer Tools", "AI Testing"],
        "interests": ["SaaS", "Developer Tools", "QA Automation", "Infrastructure Scale"],
        "email_pattern": "firstname@browserstack.com (pattern)",
    },
    {
        "name": "Abhinav Asthana",
        "role": "Co-founder & CEO",
        "company": "Postman",
        "sector": "SaaS",
        "location": "Bangalore",
        "stage": "Late Stage",
        "company_size": "1000+",
        "website": "https://postman.com",
        "about": "API platform used by over 30 million developers to design, test, and collaborate.",
        "tech_stack": ["Node.js", "TypeScript", "React", "Go", "AWS", "REST APIs"],
        "hiring_focus": ["Developer Experience", "Distributed Systems", "Frontend Engineering", "AI API Tools"],
        "interests": ["SaaS", "Developer Tools", "API Ecosystem", "Open Standards"],
        "email_pattern": "firstname@postman.com (pattern)",
    },
    {
        "name": "Tanmai Gopal",
        "role": "Co-founder & CEO",
        "company": "Hasura",
        "sector": "AI",
        "location": "Bangalore",
        "stage": "Series C",
        "company_size": "100-500",
        "website": "https://hasura.io",
        "about": "Data access infrastructure and PromptQL platform turning enterprise data into accurate AI APIs.",
        "tech_stack": ["Haskell", "Python", "TypeScript", "GraphQL", "PostgreSQL", "Docker"],
        "hiring_focus": ["AI Agents", "Compiler & Query Engines", "Developer Relations", "Backend Engineering"],
        "interests": ["AI", "Developer Tools", "GraphQL", "Enterprise Data"],
        "email_pattern": "firstname@hasura.io (pattern)",
    },
    {
        "name": "Vasanth Kamath",
        "role": "Co-founder & CEO",
        "company": "Smallcase",
        "sector": "Fintech",
        "location": "Bangalore",
        "stage": "Series C",
        "company_size": "100-500",
        "website": "https://smallcase.com",
        "about": "Thematic equity portfolios and wealth-tech APIs powering Indian brokerages.",
        "tech_stack": ["Node.js", "Python", "React", "TypeScript", "MongoDB", "AWS"],
        "hiring_focus": ["Full Stack", "Data Analysis", "Quant Research", "Product Engineering"],
        "interests": ["Fintech", "Thematic Investing", "Wealth APIs", "Clean Design"],
        "email_pattern": "firstname@smallcase.com (pattern)",
    },
    {
        "name": "Jitendra Gupta",
        "role": "Founder & CEO",
        "company": "Jupiter",
        "sector": "Fintech",
        "location": "Mumbai",
        "stage": "Series C",
        "company_size": "500-2000",
        "website": "https://jupiter.money",
        "about": "Digital banking and personal finance app helping salaried Indians track and save money.",
        "tech_stack": ["Java", "Go", "Python", "React", "PostgreSQL", "AWS"],
        "hiring_focus": ["Backend Engineering", "Data Science", "Mobile Engineering", "Product Management"],
        "interests": ["Fintech", "Neobanking", "Personal Finance", "Consumer UX"],
        "email_pattern": "firstname@jupiter.money (pattern)",
    },
    {
        "name": "Sujith Narayanan",
        "role": "Co-founder & CEO",
        "company": "Fi Money",
        "sector": "Fintech",
        "location": "Bangalore",
        "stage": "Series C",
        "company_size": "100-500",
        "website": "https://fi.money",
        "about": "Smart money management and automated savings account built for digital natives.",
        "tech_stack": ["Go", "Python", "TypeScript", "React", "PostgreSQL", "GCP"],
        "hiring_focus": ["Backend Engineering", "Financial Analytics", "Full Stack", "Security"],
        "interests": ["Fintech", "Personal Finance", "Automated Savings", "Clean UX"],
        "email_pattern": "firstname@epifi.com (pattern)",
    },
    {
        "name": "Rajan Bajaj",
        "role": "Founder & CEO",
        "company": "Slice",
        "sector": "Fintech",
        "location": "Bangalore",
        "stage": "Series C",
        "company_size": "500-2000",
        "website": "https://sliceit.com",
        "about": "Modern consumer banking, UPI credit, and payments product for Gen-Z India.",
        "tech_stack": ["Go", "Node.js", "Python", "React", "PostgreSQL", "AWS"],
        "hiring_focus": ["Risk Modeling", "Backend Engineering", "Mobile Engineering", "Data Analysis"],
        "interests": ["Fintech", "Consumer Banking", "Credit Underwriting", "Minimal Design"],
        "email_pattern": "firstname@sliceit.com (pattern)",
    },
    {
        "name": "Shashank Kumar",
        "role": "Co-founder & CEO",
        "company": "DeHaat",
        "sector": "Agritech",
        "location": "Gurugram",
        "stage": "Series D",
        "company_size": "500-2000",
        "website": "https://agrevolution.in",
        "about": "Full-stack agritech platform providing advisory, inputs, and market linkage to Indian farmers.",
        "tech_stack": ["Python", "Django", "React", "SQL", "Machine Learning", "AWS"],
        "hiring_focus": ["Data Science", "Supply Chain Tech", "Backend Engineering", "Field Analytics"],
        "interests": ["Agritech", "Rural Supply Chain", "Precision Farming", "Climate Resilience"],
        "email_pattern": "firstname@agrevolution.in (pattern)",
    },
]


# ==============================================================================
# 4. HELPER FUNCTIONS
# ==============================================================================
SECTOR_KEYWORDS = {
    "Fintech": ["fintech", "finance", "payments", "upi", "banking", "trading", "investing", "stocks", "credit", "wealth"],
    "HealthTech": ["healthtech", "healthcare", "health", "medical", "fitness", "wellness", "clinic", "pharma", "telemedicine"],
    "EdTech": ["edtech", "education", "learning", "teaching", "students", "courses", "upskilling", "exam"],
    "SaaS": ["saas", "b2b", "developer tools", "api", "cloud", "enterprise software", "crm", "billing", "testing"],
    "D2C": ["d2c", "ecommerce", "e-commerce", "consumer brand", "retail", "marketplace", "shopping"],
    "AI": ["ai", "artificial intelligence", "llm", "genai", "generative ai", "machine learning", "nlp", "agents", "deep learning"],
    "Logistics": ["logistics", "supply chain", "delivery", "quick commerce", "mobility", "fleet", "routing", "dispatch"],
    "Agritech": ["agritech", "agriculture", "farming", "farmers", "agri", "rural supply"],
}

SKILL_ALIASES = {
    "Go": ["go", "golang"],
    "C++": ["c++", "cpp"],
    "JavaScript": ["javascript", "js"],
    "TypeScript": ["typescript", "ts"],
    "Node.js": ["node.js", "nodejs", "node js"],
    "Next.js": ["next.js", "nextjs"],
    "PostgreSQL": ["postgresql", "postgres"],
    "Machine Learning": ["machine learning", "ml", "deep learning", "scikit-learn", "sklearn"],
    "Data Analysis": ["data analysis", "data analytics", "analytics", "excel", "power bi", "tableau"],
    "REST APIs": ["rest api", "rest apis", "restful"],
    "Product Management": ["product management", "product manager", "prd"],
    "UI/UX": ["ui/ux", "ux design", "ui design", "figma"],
}

SKILL_TO_FOCUS_MAP = {
    "Python": ["backend", "data", "ml", "ai", "automation", "scripting"],
    "SQL": ["data", "analytics", "backend", "database"],
    "Data Analysis": ["data", "analytics", "forecasting", "risk", "growth"],
    "Pandas": ["data", "analytics", "ml"],
    "Machine Learning": ["ml", "ai", "recommendation", "forecasting", "risk", "personalization", "vision"],
    "PyTorch": ["ml", "ai", "llm", "vision"],
    "TensorFlow": ["ml", "ai", "vision"],
    "React": ["frontend", "full stack", "product engineering", "ui"],
    "Next.js": ["frontend", "full stack"],
    "JavaScript": ["frontend", "full stack", "web"],
    "TypeScript": ["frontend", "full stack", "developer"],
    "Node.js": ["backend", "full stack", "api"],
    "FastAPI": ["backend", "api", "ai"],
    "Django": ["backend", "full stack"],
    "Flask": ["backend", "api"],
    "Streamlit": ["data", "ai", "internal tools", "analytics"],
    "Go": ["backend", "distributed", "systems", "infrastructure", "high-throughput"],
    "Java": ["backend", "distributed", "systems", "payments"],
    "C++": ["systems", "low-latency", "firmware", "robotics"],
    "PostgreSQL": ["backend", "data", "database"],
    "Docker": ["infrastructure", "devops", "cloud", "reliability"],
    "Kubernetes": ["infrastructure", "devops", "cloud", "reliability"],
    "AWS": ["cloud", "backend", "infrastructure"],
    "GCP": ["cloud", "backend", "data"],
    "GraphQL": ["api", "backend", "full stack"],
    "REST APIs": ["api", "backend", "developer"],
    "Product Management": ["product management", "product", "growth"],
    "UI/UX": ["design", "frontend", "consumer ux", "product"],
}

CITY_LIST = ["Bangalore", "Mumbai", "Gurugram", "Noida", "Chennai", "Delhi NCR", "Delhi", "Hyderabad", "Pune"]


def _contains_term(text_lower: str, term: str) -> bool:
    """Case-insensitive boundary match that handles punctuation like C++ and Node.js."""
    escaped = re.escape(term.lower())
    pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
    return re.search(pattern, text_lower) is not None


def extract_profile_from_text(text: str) -> dict:
    """Extract skills, education, interests, contact info, and summary from CV text."""
    if not text or not text.strip():
        return {
            "name": "",
            "email": "",
            "college": "",
            "degree": "",
            "graduation_year": "",
            "past_company": "",
            "skills": [],
            "interests": [],
            "preferred_location": "Any / Remote",
            "preferred_stage": "Any",
            "summary": "",
        }

    text_lower = text.lower()
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    # Detect name from top line if it looks like a person's name
    detected_name = ""
    for line in lines[:4]:
        if "@" in line or "http" in line.lower() or "resume" in line.lower() or "curriculum" in line.lower():
            continue
        words = line.split()
        if 1 <= len(words) <= 4 and all(re.match(r"^[A-Za-z.\-']+$", w) for w in words):
            detected_name = line
            break

    # Detect email
    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    detected_email = email_match.group(0) if email_match else ""

    # Detect skills against MASTER_SKILLS + aliases
    detected_skills = []
    for skill in MASTER_SKILLS:
        terms = SKILL_ALIASES.get(skill, [skill])
        if any(_contains_term(text_lower, t) for t in terms):
            detected_skills.append(skill)

    # Detect college / university line
    detected_college = ""
    college_markers = ["iit", "nit", "iiit", "bits", "university", "institute", "college", "school of"]
    for line in lines:
        line_l = line.lower()
        if any(_contains_term(line_l, marker) for marker in college_markers):
            detected_college = line[:90]
            break

    # Detect degree
    detected_degree = ""
    degree_patterns = [
        r"\bB\.?\s?Tech\b[^\n,|]{0,40}",
        r"\bB\.?\s?E\.?\b[^\n,|]{0,40}",
        r"\bM\.?\s?Tech\b[^\n,|]{0,40}",
        r"\bB\.?\s?Sc\.?\b[^\n,|]{0,40}",
        r"\bM\.?\s?Sc\.?\b[^\n,|]{0,40}",
        r"\bBCA\b[^\n,|]{0,30}",
        r"\bMCA\b[^\n,|]{0,30}",
        r"\bMBA\b[^\n,|]{0,30}",
        r"\bBachelor[^\n,|]{0,40}",
        r"\bMaster[^\n,|]{0,40}",
    ]
    for pat in degree_patterns:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            detected_degree = m.group(0).strip(" -|,.")
            break

    # Detect graduation year
    year_matches = re.findall(r"\b(202[0-9]|2030)\b", text)
    detected_year = year_matches[-1] if year_matches else ""

    # Detect past company / internship line
    detected_past = ""
    exp_markers = ["intern", "software engineer", "developer", "analyst", "worked at", "experience"]
    for idx, line in enumerate(lines):
        line_l = line.lower()
        if any(m in line_l for m in exp_markers) and len(line) > 8:
            if line_l in {"experience", "work experience", "internships"} and idx + 1 < len(lines):
                detected_past = lines[idx + 1][:90]
            else:
                detected_past = line[:90]
            break

    # Detect sector interests from keywords
    detected_interests = []
    for sector, keywords in SECTOR_KEYWORDS.items():
        if any(_contains_term(text_lower, kw) for kw in keywords):
            detected_interests.append(sector)

    # Detect city preference if mentioned
    detected_location = "Any / Remote"
    for city in ["Bangalore", "Mumbai", "Gurugram", "Noida", "Chennai"]:
        if _contains_term(text_lower, city) or (city == "Bangalore" and _contains_term(text_lower, "bengaluru")):
            detected_location = city
            break

    # Build a concise factual summary from extracted info
    summary_parts = []
    if detected_degree:
        summary_parts.append(detected_degree)
    if detected_skills:
        summary_parts.append(f"building with {', '.join(detected_skills[:4])}")
    if detected_interests:
        summary_parts.append(f"interested in {', '.join(detected_interests[:2])}")
    detected_summary = "; ".join(summary_parts).capitalize() + "." if summary_parts else ""

    return {
        "name": detected_name,
        "email": detected_email,
        "college": detected_college,
        "degree": detected_degree,
        "graduation_year": detected_year,
        "past_company": detected_past,
        "skills": detected_skills,
        "interests": detected_interests,
        "preferred_location": detected_location,
        "preferred_stage": "Any",
        "summary": detected_summary,
    }


def _stage_bucket(stage: str) -> str:
    """Group startup funding stages into user-friendly preference buckets."""
    if stage in {"Public", "Late Stage"}:
        return "Late Stage / Public"
    if stage in {"Growth", "Series B", "Series C", "Series D"}:
        return "Growth / Series B-D"
    if stage == "Bootstrapped":
        return "Bootstrapped"
    return "Any"


def calculate_match_score(user_profile: dict, person: dict) -> dict:
    """Compute an explainable 0-100 match score with 5-criterion breakdown."""
    user_interests = [s.strip() for s in user_profile.get("interests", []) if s.strip()]
    user_skills = [s.strip() for s in user_profile.get("skills", []) if s.strip()]
    pref_location = user_profile.get("preferred_location", "Any / Remote")
    pref_stage = user_profile.get("preferred_stage", "Any")
    summary_text = user_profile.get("summary", "")

    common_items = []
    reasons = []

    # 1. Sector interest match (max 30)
    person_sector = person["sector"]
    person_interests_lower = [i.lower() for i in person["interests"]]
    if person_sector in user_interests:
        sector_pts = 30
        sector_reason = f"Matches your target sector ({person_sector})"
        common_items.append(f"Shared sector focus in {person_sector}")
        reasons.append(f"Both focused on {person_sector}")
    elif any(ui.lower() in " ".join(person_interests_lower) for ui in user_interests):
        sector_pts = 15
        sector_reason = f"Adjacent to {person_sector} via shared sector themes"
    else:
        sector_pts = 0
        sector_reason = f"{person['company']} is in {person_sector} (outside your selected sectors)"

    # 2. Skill vs company tech_stack / hiring_focus match (max 30)
    stack_lower = {s.lower(): s for s in person["tech_stack"]}
    focus_joined = " ".join(person["hiring_focus"]).lower()

    direct_stack_matches = []
    focus_matches = []
    for skill in user_skills:
        sl = skill.lower()
        if sl in stack_lower:
            direct_stack_matches.append(stack_lower[sl])
        else:
            mapped_terms = SKILL_TO_FOCUS_MAP.get(skill, [sl])
            if any(term in focus_joined for term in mapped_terms):
                focus_matches.append(skill)

    matched_all = list(dict.fromkeys(direct_stack_matches + focus_matches))
    if direct_stack_matches or focus_matches:
        weighted = len(direct_stack_matches) * 9 + len(focus_matches) * 6
        skill_pts = min(30, weighted)
        skill_reason = f"Matched: {', '.join(matched_all[:5])}"
        if direct_stack_matches:
            common_items.append(f"Tech stack overlap: {', '.join(direct_stack_matches[:4])}")
            reasons.append(f"Your {' + '.join(direct_stack_matches[:3])} matches their stack")
        elif focus_matches:
            common_items.append(f"Skills align with hiring focus: {', '.join(focus_matches[:3])}")
            reasons.append(f"Your {' + '.join(focus_matches[:2])} fits their hiring focus")
    else:
        skill_pts = 0
        skill_reason = f"Stack uses {', '.join(person['tech_stack'][:3])}"

    # 3. Location match (max 15)
    person_loc = person["location"]
    ncr_cities = {"Gurugram", "Noida", "Delhi NCR", "Delhi"}
    if pref_location == "Any / Remote":
        loc_pts = 7
        loc_reason = "Neutral — no location preference set"
    elif pref_location == person_loc:
        loc_pts = 15
        loc_reason = f"Exact location match ({person_loc})"
        common_items.append(f"Preferred city match: {person_loc}")
        reasons.append(f"Located in your preferred city ({person_loc})")
    elif pref_location in ncr_cities and person_loc in ncr_cities:
        loc_pts = 12
        loc_reason = f"Delhi NCR match ({person_loc} near {pref_location})"
        common_items.append(f"Delhi NCR region match ({person_loc})")
    else:
        loc_pts = 0
        loc_reason = f"Based in {person_loc} (you selected {pref_location})"

    # 4. Company stage / size preference (max 10)
    bucket = _stage_bucket(person["stage"])
    if pref_stage == "Any":
        stage_pts = 5
        stage_reason = "Neutral — no stage preference set"
    elif pref_stage == bucket:
        stage_pts = 10
        stage_reason = f"Matches your preferred stage ({person['stage']})"
        common_items.append(f"Stage match: {person['stage']} ({person['company_size']})")
    else:
        stage_pts = 2
        stage_reason = f"{person['stage']} stage ({person['company_size']} employees)"

    # 5. Common interest keywords (max 15)
    user_blob = " ".join(
        [
            summary_text,
            " ".join(user_interests),
            " ".join(user_skills),
            user_profile.get("past_company", ""),
        ]
    ).lower()
    target_tokens = set()
    for phrase in person["interests"] + person["hiring_focus"] + [person["about"]]:
        for word in re.findall(r"[a-zA-Z]{3,}", phrase.lower()):
            if word not in {"and", "for", "the", "with", "indian", "india", "building", "platform", "across", "using"}:
                target_tokens.add(word)

    user_tokens = set(re.findall(r"[a-zA-Z]{3,}", user_blob))
    # Also expand user's sector keywords so domain terms match cleanly
    for sector in user_interests:
        for kw in SECTOR_KEYWORDS.get(sector, []):
            for w in kw.split():
                user_tokens.add(w.lower())

    overlap_words = sorted(target_tokens & user_tokens)
    if overlap_words:
        kw_pts = min(15, len(overlap_words) * 5)
        kw_reason = f"Shared keywords: {', '.join(overlap_words[:4])}"
        common_items.append(f"Shared themes: {', '.join(overlap_words[:4])}")
        if len(reasons) < 3:
            reasons.append(f"Shared interest keywords: {', '.join(overlap_words[:3])}")
    else:
        kw_pts = 0
        kw_reason = "No direct keyword overlap in summary and founder interests"

    if not reasons:
        reasons.append(f"{person['company']} is hiring for {', '.join(person['hiring_focus'][:2])}")

    total = min(100, sector_pts + skill_pts + loc_pts + stage_pts + kw_pts)

    breakdown = [
        {"criterion": "Sector Interest Match", "points": sector_pts, "max_points": 30, "reason": sector_reason},
        {"criterion": "Skills vs Tech Stack & Hiring", "points": skill_pts, "max_points": 30, "reason": skill_reason},
        {"criterion": "Location Match", "points": loc_pts, "max_points": 15, "reason": loc_reason},
        {"criterion": "Company Stage & Size", "points": stage_pts, "max_points": 10, "reason": stage_reason},
        {"criterion": "Common Interest Keywords", "points": kw_pts, "max_points": 15, "reason": kw_reason},
    ]

    return {
        "total": total,
        "breakdown": breakdown,
        "reasons": reasons[:3],
        "common_items": common_items,
        "matched_skills": matched_all,
    }


def generate_email(user_profile: dict, person: dict, match_info: dict, variant: int = 0) -> tuple[list[str], str]:
    """Generate template-based subject options and body strictly from real profile and company facts."""
    founder_first = person["name"].split()[0]
    company = person["company"]
    sector = person["sector"]
    about_line = person["about"].rstrip(".")

    user_name = user_profile.get("name", "").strip() or "Candidate"
    user_email = user_profile.get("email", "").strip()
    college = user_profile.get("college", "").strip()
    degree = user_profile.get("degree", "").strip()
    grad_year = user_profile.get("graduation_year", "").strip()
    past_company = user_profile.get("past_company", "").strip()
    user_skills = user_profile.get("skills", [])
    summary = user_profile.get("summary", "").strip()

    matched_skills = match_info.get("matched_skills", [])
    skills_to_cite = matched_skills[:3] if matched_skills else user_skills[:3]
    skills_text = ", ".join(skills_to_cite)

    focus_area = person["hiring_focus"][0] if person["hiring_focus"] else f"{sector} engineering"
    college_tag = college if college else "student/builder"

    # Subject variants (strictly factual)
    subjects = [
        f"Internship / early-career interest at {company} — {user_name}",
        f"{skills_to_cite[0] + ' & ' if skills_to_cite else ''}{sector} interest at {company}",
        f"Quick note from {user_name} ({college_tag}) re: {company}",
    ]

    # Line 1: Company / sector hook
    hook_options = [
        f"I have been following {company}'s work in {sector} — specifically {about_line.lower()}.",
        f"I am reaching out because {company}'s focus in {sector} ({about_line.lower()}) aligns closely with the work I want to do.",
    ]
    hook_line = hook_options[variant % len(hook_options)]

    # Line 2: User background + common ground (strictly from saved profile)
    bg_parts = []
    if degree and college:
        yr = f" (Class of {grad_year})" if grad_year else ""
        bg_parts.append(f"I am pursuing {degree} at {college}{yr}")
    elif college:
        yr = f" (Class of {grad_year})" if grad_year else ""
        bg_parts.append(f"I am at {college}{yr}")
    elif degree:
        bg_parts.append(f"My academic background is in {degree}")

    if past_company:
        bg_parts.append(f"with prior experience at {past_company}")

    bg_sentence = ", ".join(bg_parts) + "." if bg_parts else ""
    if summary and not bg_sentence:
        bg_sentence = summary if summary.endswith(".") else summary + "."

    if skills_text and matched_skills:
        connect_sentence = (
            f"I work with {skills_text}, which overlaps directly with {company}'s tech stack and {focus_area.lower()} focus."
        )
    elif skills_text:
        connect_sentence = f"My hands-on skills include {skills_text}."
    elif sector in user_profile.get("interests", []):
        connect_sentence = f"I am actively focused on opportunities in {sector}."
    else:
        connect_sentence = ""

    background_block = " ".join(p for p in [bg_sentence, connect_sentence] if p).strip()

    # Line 3: Value proposition
    value_options = [
        f"I would love to contribute to {company}'s {focus_area.lower()} efforts by shipping practical, reliable work from day one.",
        f"If your team has room for an energetic contributor in {focus_area.lower()}, I would welcome the chance to add value at {company}.",
    ]
    value_line = value_options[variant % len(value_options)]

    # Line 4: Soft CTA
    cta_options = [
        f"Would you or someone on your engineering/hiring team be open to a brief 15-minute chat about internship or entry-level opportunities at {company}?",
        f"If it makes sense, could we schedule a quick 15-minute conversation on how I might support {company} through an internship or early-career role?",
    ]
    cta_line = cta_options[variant % len(cta_options)]

    # Sign-off
    signoff_lines = ["Best regards,", user_name]
    if college:
        signoff_lines.append(college)
    if user_email:
        signoff_lines.append(user_email)
    signoff = "\n".join(signoff_lines)

    paragraphs = [f"Hi {founder_first},", hook_line]
    if background_block:
        paragraphs.append(background_block)
    paragraphs.extend([value_line, cta_line, signoff])

    return subjects, "\n\n".join(paragraphs)


def person_key(person: dict) -> str:
    """Stable identifier for each founder entry."""
    return f"{person['name']}::{person['company']}"


def get_person_index_by_key(key: str) -> int:
    """Return index in STARTUPS_DB for a person key, defaulting to 0."""
    for idx, p in enumerate(STARTUPS_DB):
        if person_key(p) == key:
            return idx
    return 0


def navigate_to(page_name: str, person_idx: int | None = None) -> None:
    """Queue navigation to a target page and optionally select a person."""
    if person_idx is not None:
        st.session_state.selected_person_idx = person_idx
    st.session_state.pending_page = page_name


# ==============================================================================
# 5. SESSION STATE INIT
# ==============================================================================
PAGES = [
    "Add Your Background",
    "Find the Right People",
    "Profile View",
    "Review and Send Emails",
    "Track Outreach",
]

STATUS_OPTIONS = [
    "Not Contacted",
    "Drafted",
    "Sent (Test)",
    "Replied",
    "In Conversation",
]

if "user_profile" not in st.session_state:
    st.session_state.user_profile = None

if "cv_extracted" not in st.session_state:
    st.session_state.cv_extracted = None

if "cv_file_sig" not in st.session_state:
    st.session_state.cv_file_sig = None

if "restore_file_sig" not in st.session_state:
    st.session_state.restore_file_sig = None

if "selected_person_idx" not in st.session_state:
    st.session_state.selected_person_idx = 0

if "outreach_log" not in st.session_state:
    st.session_state.outreach_log = {}

if "email_variant" not in st.session_state:
    st.session_state.email_variant = 0

if "nav_page" not in st.session_state:
    st.session_state.nav_page = PAGES[0]

if "pending_page" in st.session_state and st.session_state.pending_page in PAGES:
    st.session_state.nav_page = st.session_state.pop("pending_page")


# ==============================================================================
# 6. UI - SIDEBAR NAVIGATION + 5 PAGES
# ==============================================================================
with st.sidebar:
    st.markdown("### Outreach")
    st.markdown('<div class="muted" style="margin-bottom: 1rem;">Indian Startup Cold Email Tool</div>', unsafe_allow_html=True)

    current_page = st.radio(
        "Navigation",
        PAGES,
        key="nav_page",
        label_visibility="collapsed",
    )

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    if st.session_state.user_profile:
        prof = st.session_state.user_profile
        st.markdown(f"**{prof.get('name') or 'Profile Saved'}**")
        meta_bits = [b for b in [prof.get("college"), prof.get("preferred_location")] if b]
        if meta_bits:
            st.markdown(f'<div class="muted">{" · ".join(meta_bits)}</div>', unsafe_allow_html=True)
        skill_count = len(prof.get("skills", []))
        interest_count = len(prof.get("interests", []))
        st.markdown(
            f'<div class="muted" style="margin-top:0.35rem;">{skill_count} skills · {interest_count} sectors</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown('<div class="muted">No profile saved yet. Start on Page 1.</div>', unsafe_allow_html=True)

    drafted_cnt = sum(1 for v in st.session_state.outreach_log.values() if v.get("status") == "Drafted")
    sent_cnt = sum(1 for v in st.session_state.outreach_log.values() if v.get("status") == "Sent (Test)")
    st.markdown(
        f'<div class="muted" style="margin-top:0.75rem;">Drafted: {drafted_cnt} · Sent (Test): {sent_cnt}</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    backup_payload = json.dumps(
        {
            "user_profile": st.session_state.user_profile,
            "outreach_log": st.session_state.outreach_log,
        },
        indent=2,
    )
    st.download_button(
        "Download my data (JSON)",
        data=backup_payload,
        file_name="outreach_backup.json",
        mime="application/json",
        use_container_width=True,
    )
    restore_file = st.file_uploader("Restore from JSON", type=["json"], key="restore_json_uploader")
    if restore_file is not None:
        r_sig = f"{restore_file.name}:{restore_file.size}"
        if st.session_state.restore_file_sig != r_sig:
            try:
                loaded = json.loads(restore_file.read().decode("utf-8"))
                if not isinstance(loaded, dict) or "outreach_log" not in loaded:
                    st.error("Invalid backup file format.")
                else:
                    restored_profile = loaded.get("user_profile")
                    restored_log = loaded.get("outreach_log")
                    if restored_profile is not None and not isinstance(restored_profile, dict):
                        st.error("Invalid user_profile in backup JSON.")
                    elif not isinstance(restored_log, dict):
                        st.error("Invalid outreach_log in backup JSON.")
                    else:
                        st.session_state.user_profile = restored_profile
                        st.session_state.outreach_log = restored_log
                        for k in list(st.session_state.keys()):
                            if k.startswith(("draft_subject_", "draft_body_", "subj_choice_")):
                                del st.session_state[k]
                        st.session_state.restore_file_sig = r_sig
                        st.success("Backup restored.")
                        st.rerun()
            except Exception as exc:
                st.error(f"Could not read JSON backup: {exc}")


def _render_profile_summary_card(profile: dict) -> None:
    """Display a clean summary card of the saved user profile."""
    name = html.escape(profile.get("name") or "Unnamed")
    email = html.escape(profile.get("email") or "Not provided")
    college = html.escape(profile.get("college") or "Not provided")
    degree = html.escape(profile.get("degree") or "Not provided")
    grad_year = html.escape(str(profile.get("graduation_year") or "—"))
    past = html.escape(profile.get("past_company") or "None listed")
    loc = html.escape(profile.get("preferred_location") or "Any / Remote")
    stage = html.escape(profile.get("preferred_stage") or "Any")
    summary = html.escape(profile.get("summary") or "No summary provided.")

    skills_html = "".join(f'<span class="tag-pill">{html.escape(s)}</span>' for s in profile.get("skills", []))
    interests_html = "".join(
        f'<span class="tag-pill-accent">{html.escape(i)}</span>' for i in profile.get("interests", [])
    )

    st.markdown(
        f"""
        <div class="static-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.5rem;">
                <div>
                    <div style="font-weight:600; font-size:1rem;">{name}</div>
                    <div class="muted">{degree} · {college} ({grad_year})</div>
                </div>
                <div class="muted">{email}</div>
            </div>
            <p style="margin-top:0.65rem; margin-bottom:0.65rem;">{summary}</p>
            <div class="muted" style="margin-bottom:0.4rem;">
                Past Experience: {past} · Preferred Location: {loc} · Stage: {stage}
            </div>
            <div class="tag-row">{skills_html or '<span class="muted">No skills added</span>'}</div>
            <div class="tag-row">{interests_html or '<span class="muted">No sectors selected</span>'}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _profile_editor_form(defaults: dict, key_prefix: str, submit_label: str) -> None:
    """Render editable profile fields and persist to st.session_state.user_profile."""
    known_skills = [s for s in defaults.get("skills", []) if s in MASTER_SKILLS]
    extra_skills_default = ", ".join([s for s in defaults.get("skills", []) if s not in MASTER_SKILLS])

    location_options = ["Any / Remote", "Bangalore", "Mumbai", "Gurugram", "Noida", "Chennai"]
    default_loc = defaults.get("preferred_location", "Any / Remote")
    loc_idx = location_options.index(default_loc) if default_loc in location_options else 0

    stage_options = ["Any", "Growth / Series B-D", "Late Stage / Public", "Bootstrapped"]
    default_stage = defaults.get("preferred_stage", "Any")
    stage_idx = stage_options.index(default_stage) if default_stage in stage_options else 0

    with st.form(key=f"{key_prefix}_form"):
        col1, col2 = st.columns(2)
        with col1:
            full_name = st.text_input("Full Name *", value=defaults.get("name", ""), placeholder="e.g. Aarav Sharma")
            college = st.text_input("College / University", value=defaults.get("college", ""), placeholder="e.g. NIT Trichy")
            grad_year = st.text_input("Graduation Year", value=str(defaults.get("graduation_year", "")), placeholder="e.g. 2026")
            pref_location = st.selectbox("Preferred Location", location_options, index=loc_idx)
        with col2:
            email = st.text_input("Your Email (for simulated test send)", value=defaults.get("email", ""), placeholder="e.g. aarav@example.com")
            degree = st.text_input("Degree", value=defaults.get("degree", ""), placeholder="e.g. B.Tech Computer Science")
            past_company = st.text_input("Past Company / Internship", value=defaults.get("past_company", ""), placeholder="e.g. Backend Intern at Acme Labs")
            pref_stage = st.selectbox("Preferred Company Stage", stage_options, index=stage_idx)

        selected_skills = st.multiselect(
            "Skills",
            options=MASTER_SKILLS,
            default=known_skills,
        )
        extra_skills_raw = st.text_input(
            "Additional Skills (comma-separated)",
            value=extra_skills_default,
            placeholder="e.g. LangChain, Kafka, Figma",
        )
        selected_interests = st.multiselect(
            "Interests / Sectors you want to work in",
            options=SECTORS,
            default=[i for i in defaults.get("interests", []) if i in SECTORS],
        )
        summary = st.text_input(
            "One-line summary about you",
            value=defaults.get("summary", ""),
            placeholder="e.g. Final-year CS student building Python APIs and data tools for fintech products.",
        )

        submitted = st.form_submit_button(submit_label, type="primary")
        if submitted:
            if not full_name.strip():
                st.error("Please enter your Full Name before saving.")
                return

            extra_skills = [s.strip() for s in extra_skills_raw.split(",") if s.strip()]
            combined_skills = list(dict.fromkeys(selected_skills + extra_skills))

            st.session_state.user_profile = {
                "name": full_name.strip(),
                "email": email.strip(),
                "college": college.strip(),
                "degree": degree.strip(),
                "graduation_year": grad_year.strip(),
                "past_company": past_company.strip(),
                "skills": combined_skills,
                "interests": selected_interests,
                "preferred_location": pref_location,
                "preferred_stage": pref_stage,
                "summary": summary.strip(),
            }
            st.success("Profile saved. You can now rank and match with startup founders on Page 2.")


# ------------------------------------------------------------------------------
# PAGE 1 - ADD YOUR BACKGROUND
# ------------------------------------------------------------------------------
if current_page == "Add Your Background":
    st.title("Add Your Background")
    st.markdown(
        '<div class="page-subtitle">Upload your CV or fill in your details so we can rank Indian startup founders by real overlap.</div>',
        unsafe_allow_html=True,
    )

    tab_cv, tab_manual = st.tabs(["Upload CV", "Manual Entry"])

    with tab_cv:
        uploaded = st.file_uploader("Upload your CV (PDF or TXT)", type=["pdf", "txt"])
        if uploaded is not None:
            file_sig = f"{uploaded.name}:{uploaded.size}"
            if st.session_state.cv_file_sig != file_sig:
                raw_text = ""
                extraction_error = None
                if uploaded.name.lower().endswith(".pdf"):
                    if PyPDF2 is None:
                        extraction_error = (
                            "PyPDF2 is not installed in this environment, so PDF parsing is unavailable. "
                            "Please upload a .txt version of your CV or use the Manual Entry tab."
                        )
                    else:
                        try:
                            reader = PyPDF2.PdfReader(io.BytesIO(uploaded.read()))
                            pages_text = [page.extract_text() or "" for page in reader.pages]
                            raw_text = "\n".join(pages_text).strip()
                            if not raw_text:
                                extraction_error = (
                                    "Could not extract selectable text from this PDF (it may be scanned). "
                                    "Please upload a .txt CV or enter your details manually."
                                )
                        except Exception as exc:
                            extraction_error = f"Failed to read PDF: {exc}"
                else:
                    raw_bytes = uploaded.read()
                    try:
                        raw_text = raw_bytes.decode("utf-8")
                    except UnicodeDecodeError:
                        raw_text = raw_bytes.decode("latin-1", errors="ignore")

                if extraction_error:
                    st.warning(extraction_error)
                    st.session_state.cv_extracted = None
                else:
                    st.session_state.cv_extracted = {
                        "raw_text": raw_text,
                        "profile": extract_profile_from_text(raw_text),
                    }
                    st.session_state.cv_file_sig = file_sig

            if st.session_state.cv_extracted:
                st.info("Extracted fields from your CV below. Review or edit anything before saving.")
                with st.expander("View extracted CV text"):
                    st.text(st.session_state.cv_extracted["raw_text"][:4000])
                _profile_editor_form(
                    st.session_state.cv_extracted["profile"],
                    key_prefix="cv",
                    submit_label="Save Extracted Profile",
                )
        else:
            st.markdown(
                '<div class="static-card"><div class="muted">Upload a PDF or plain-text (.txt) resume to auto-detect your skills, education, and sector interests.</div></div>',
                unsafe_allow_html=True,
            )

    with tab_manual:
        existing = st.session_state.user_profile or {}
        _profile_editor_form(existing, key_prefix="manual", submit_label="Save Profile")

    if st.session_state.user_profile:
        st.markdown("## Saved Profile")
        _render_profile_summary_card(st.session_state.user_profile)
        if st.button("Find Matching Founders", type="primary"):
            navigate_to("Find the Right People")
            st.rerun()


# ------------------------------------------------------------------------------
# PAGE 2 - FIND THE RIGHT PEOPLE
# ------------------------------------------------------------------------------
elif current_page == "Find the Right People":
    st.title("Find the Right People")
    st.markdown(
        '<div class="page-subtitle">All 35 Indian startup founders ranked by explainable overlap with your background.</div>',
        unsafe_allow_html=True,
    )

    if not st.session_state.user_profile:
        st.warning("Please add and save your background on Page 1 first so we can calculate match scores.")
        if st.button("Go to Add Your Background", type="primary"):
            navigate_to("Add Your Background")
            st.rerun()
    else:
        user_prof = st.session_state.user_profile

        # Filters row
        f1, f2, f3, f4 = st.columns([2, 1.3, 1.3, 1.4])
        with f1:
            search_query = st.text_input("Search company or founder", placeholder="e.g. Zerodha, Kunal, SaaS...")
        with f2:
            sector_filter = st.multiselect("Sector", options=SECTORS, default=[])
        with f3:
            all_locations = sorted({p["location"] for p in STARTUPS_DB})
            location_filter = st.selectbox("Location", options=["All"] + all_locations)
        with f4:
            min_score = st.slider("Min Match Score", min_value=0, max_value=100, value=0, step=5)

        ranked = []
        for idx, person in enumerate(STARTUPS_DB):
            match_info = calculate_match_score(user_prof, person)
            if match_info["total"] < min_score:
                continue
            if sector_filter and person["sector"] not in sector_filter:
                continue
            if location_filter != "All" and person["location"] != location_filter:
                continue
            if search_query.strip():
                q = search_query.strip().lower()
                haystack = f"{person['name']} {person['company']} {person['sector']} {person['location']}".lower()
                if q not in haystack:
                    continue
            ranked.append((idx, person, match_info))

        ranked.sort(key=lambda item: (-item[2]["total"], item[1]["company"]))

        st.markdown(
            f'<div class="muted" style="margin-bottom:0.75rem;">Showing {len(ranked)} of {len(STARTUPS_DB)} founders</div>',
            unsafe_allow_html=True,
        )

        if not ranked:
            st.info("No founders match your current filters. Try lowering the minimum score or clearing filters.")
        else:
            for idx, person, match_info in ranked:
                score = match_info["total"]
                reasons_html = "".join(f"<li>{html.escape(r)}</li>" for r in match_info["reasons"])

                card_col, btn_col = st.columns([5.2, 1.1])
                with card_col:
                    st.markdown(
                        f"""
                        <div class="outreach-card">
                            <div style="display:flex; justify-content:space-between; align-items:baseline; gap:0.75rem; flex-wrap:wrap;">
                                <div>
                                    <span style="font-weight:600; font-size:1rem;">{html.escape(person['name'])}</span>
                                    <span class="muted"> · {html.escape(person['role'])} at <strong>{html.escape(person['company'])}</strong></span>
                                </div>
                                <div class="score-badge">{score}% match</div>
                            </div>
                            <div class="muted" style="margin-top:0.2rem;">
                                {html.escape(person['sector'])} · {html.escape(person['location'])} · {html.escape(person['stage'])}
                            </div>
                            <div class="progress-track">
                                <div class="progress-fill" style="width:{score}%;"></div>
                            </div>
                            <ul style="margin:0.25rem 0 0 1.1rem; padding:0; color:#374151; font-size:0.85rem;">
                                {reasons_html}
                            </ul>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with btn_col:
                    st.markdown('<div style="height:1.1rem;"></div>', unsafe_allow_html=True)
                    if st.button("View Profile", key=f"view_prof_{idx}"):
                        navigate_to("Profile View", person_idx=idx)
                        st.rerun()


# ------------------------------------------------------------------------------
# PAGE 3 - PROFILE VIEW
# ------------------------------------------------------------------------------
elif current_page == "Profile View":
    st.title("Profile View")
    st.markdown(
        '<div class="page-subtitle">Inspect company context, shared overlap, and the full 100-point match breakdown.</div>',
        unsafe_allow_html=True,
    )

    person_labels = [f"{p['name']} — {p['company']} ({p['sector']})" for p in STARTUPS_DB]
    selected_idx = st.selectbox(
        "Select Founder",
        options=list(range(len(STARTUPS_DB))),
        index=st.session_state.selected_person_idx,
        format_func=lambda i: person_labels[i],
    )
    st.session_state.selected_person_idx = selected_idx
    person = STARTUPS_DB[selected_idx]

    tech_tags = "".join(f'<span class="tag-pill">{html.escape(t)}</span>' for t in person["tech_stack"])
    hiring_tags = "".join(f'<span class="tag-pill">{html.escape(h)}</span>' for h in person["hiring_focus"])
    interest_tags = "".join(f'<span class="tag-pill-accent">{html.escape(i)}</span>' for i in person["interests"])

    st.markdown(
        f"""
        <div class="static-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.5rem;">
                <div>
                    <div style="font-size:1.15rem; font-weight:600;">{html.escape(person['name'])}</div>
                    <div class="muted">{html.escape(person['role'])} at <strong>{html.escape(person['company'])}</strong></div>
                </div>
                <a href="{html.escape(person['website'])}" target="_blank" style="color:#0F766E; font-size:0.85rem; text-decoration:none; font-weight:500;">
                    {html.escape(person['website'])}
                </a>
            </div>
            <p style="margin-top:0.75rem; margin-bottom:0.75rem;">{html.escape(person['about'])}</p>
            <div class="muted" style="margin-bottom:0.8rem;">
                Sector: {html.escape(person['sector'])} · Stage: {html.escape(person['stage'])} · Size: {html.escape(person['company_size'])} · Location: {html.escape(person['location'])}
            </div>
            <div class="muted" style="font-weight:500;">Tech Stack</div>
            <div class="tag-row">{tech_tags}</div>
            <div class="muted" style="font-weight:500; margin-top:0.5rem;">Hiring Focus</div>
            <div class="tag-row">{hiring_tags}</div>
            <div class="muted" style="font-weight:500; margin-top:0.5rem;">Interests</div>
            <div class="tag-row">{interest_tags}</div>
            <div class="muted" style="margin-top:0.5rem; font-size:0.8rem;">
                Email pattern reference: {html.escape(person['email_pattern'])}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.user_profile:
        match_info = calculate_match_score(st.session_state.user_profile, person)

        st.markdown("## What You Have in Common")
        if match_info["common_items"]:
            items_html = "".join(f"<li>{html.escape(item)}</li>" for item in match_info["common_items"])
            st.markdown(
                f'<div class="static-card"><ul style="margin:0 0 0 1.1rem; padding:0;">{items_html}</ul></div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="static-card"><div class="muted">No direct skill, sector, or keyword overlap detected yet. You can still reach out based on interest in their product.</div></div>',
                unsafe_allow_html=True,
            )

        st.markdown(f"## Match Score: {match_info['total']} / 100")
        st.markdown(
            f'<div class="progress-track" style="max-width:360px;"><div class="progress-fill" style="width:{match_info["total"]}%;"></div></div>',
            unsafe_allow_html=True,
        )

        breakdown_rows = [
            {
                "Criterion": row["criterion"],
                "Points": f"{row['points']} / {row['max_points']}",
                "Reason": row["reason"],
            }
            for row in match_info["breakdown"]
        ]
        st.table(breakdown_rows)

        if st.button("Generate Email", type="primary"):
            navigate_to("Review and Send Emails", person_idx=selected_idx)
            st.rerun()
    else:
        st.info("Save your profile on Page 1 to see what you have in common and the full match score breakdown.")
        if st.button("Go to Add Your Background", type="primary"):
            navigate_to("Add Your Background")
            st.rerun()


# ------------------------------------------------------------------------------
# PAGE 4 - REVIEW AND SEND EMAILS
# ------------------------------------------------------------------------------
elif current_page == "Review and Send Emails":
    st.title("Review and Send Emails")
    st.markdown(
        '<div class="page-subtitle">Generate a grounded cold email from your real profile, edit it freely, and send a test email to yourself.</div>',
        unsafe_allow_html=True,
    )

    if not st.session_state.user_profile:
        st.warning("Please add your background on Page 1 before generating personalised emails.")
        if st.button("Go to Add Your Background", type="primary"):
            navigate_to("Add Your Background")
            st.rerun()
    else:
        person_labels = [f"{p['name']} — {p['company']} ({p['sector']})" for p in STARTUPS_DB]
        selected_idx = st.selectbox(
            "Recipient Founder",
            options=list(range(len(STARTUPS_DB))),
            index=st.session_state.selected_person_idx,
            format_func=lambda i: person_labels[i],
        )
        st.session_state.selected_person_idx = selected_idx
        person = STARTUPS_DB[selected_idx]
        pkey = person_key(person)
        user_prof = st.session_state.user_profile

        match_info = calculate_match_score(user_prof, person)
        subjects, default_body = generate_email(
            user_prof,
            person,
            match_info,
            variant=st.session_state.email_variant,
        )

        subj_key = f"draft_subject_{pkey}"
        body_key = f"draft_body_{pkey}"
        variant_choice_key = f"subj_choice_{pkey}"

        existing_log = st.session_state.outreach_log.get(pkey, {})

        if subj_key not in st.session_state:
            st.session_state[subj_key] = existing_log.get("subject") or subjects[0]
        if body_key not in st.session_state:
            st.session_state[body_key] = existing_log.get("body") or default_body

        st.markdown(
            f'<div class="muted" style="margin-bottom:0.75rem;">Match Score: <strong style="color:#0F766E;">{match_info["total"]}%</strong> · Pattern reference: {html.escape(person["email_pattern"])} (no real email will be sent)</div>',
            unsafe_allow_html=True,
        )

        def _on_subject_template_change() -> None:
            chosen = st.session_state.get(variant_choice_key)
            if chosen:
                st.session_state[subj_key] = chosen

        st.radio(
            "Choose a subject line template",
            options=subjects,
            key=variant_choice_key,
            on_change=_on_subject_template_change,
        )

        edited_subject = st.text_input("Email Subject", key=subj_key)
        edited_body = st.text_area("Email Body (editable)", key=body_key, height=270)

        def _on_regenerate() -> None:
            st.session_state.email_variant += 1
            new_subjects, new_body = generate_email(
                user_prof,
                person,
                match_info,
                variant=st.session_state.email_variant,
            )
            st.session_state[subj_key] = new_subjects[0]
            st.session_state[body_key] = new_body

        with st.expander("Test-send setup (Gmail, session only)"):
            sender_gmail = st.text_input(
                "Sender Gmail address",
                key="gmail_sender",
                placeholder="e.g. yourname@gmail.com",
            )
            gmail_app_password = st.text_input(
                "Gmail App Password",
                type="password",
                key="gmail_app_password",
                placeholder="16-character app password",
            )
            st.caption(
                "Stored in session memory only and never saved to disk or JSON backups. "
                "Test emails always send only to your own saved email address."
            )

        col_regen, col_draft, col_send, col_sim = st.columns([1, 1, 1.55, 1.15])
        with col_regen:
            st.button("Regenerate", use_container_width=True, on_click=_on_regenerate)

        with col_draft:
            if st.button("Save Draft", use_container_width=True):
                st.session_state.outreach_log[pkey] = {
                    "founder": person["name"],
                    "company": person["company"],
                    "status": "Drafted",
                    "date": date.today().isoformat(),
                    "match_score": match_info["total"],
                    "subject": edited_subject,
                    "body": edited_body,
                }
                st.success(f"Draft saved for {person['name']} ({person['company']}).")

        with col_send:
            if st.button("Send Test Email to Myself", type="primary", use_container_width=True):
                recipient_email = user_prof.get("email", "").strip()
                sender_addr = sender_gmail.strip()
                app_pw = gmail_app_password.strip()

                if not recipient_email:
                    st.error("Add your email address on Page 1 (Add Your Background) before sending a test email.")
                elif not sender_addr or not app_pw:
                    st.info(
                        "Add your Gmail address and a Gmail App Password "
                        "(Google Account > Security > App passwords) to send a real test to yourself."
                    )
                else:
                    msg = EmailMessage()
                    msg["Subject"] = edited_subject
                    msg["From"] = sender_addr
                    msg["To"] = recipient_email
                    msg.set_content(edited_body)
                    try:
                        with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as smtp:
                            smtp.ehlo()
                            smtp.starttls()
                            smtp.ehlo()
                            smtp.login(sender_addr, app_pw)
                            smtp.send_message(msg)
                    except smtplib.SMTPAuthenticationError:
                        st.error(
                            "Gmail login failed. Make sure you entered your full Gmail address and a valid "
                            "16-character Gmail App Password (regular account passwords are not accepted)."
                        )
                    except smtplib.SMTPException as exc:
                        st.error(f"Could not send email via Gmail SMTP: {exc}")
                    except Exception as exc:
                        st.error(f"Could not connect to Gmail SMTP server: {exc}")
                    else:
                        st.session_state.outreach_log[pkey] = {
                            "founder": person["name"],
                            "company": person["company"],
                            "status": "Sent (Test)",
                            "date": date.today().isoformat(),
                            "match_score": match_info["total"],
                            "subject": edited_subject,
                            "body": edited_body,
                        }
                        st.success(f"Test email sent to {recipient_email}")

        with col_sim:
            if st.button("Simulate only", use_container_width=True):
                target_email = user_prof.get("email", "").strip() or "your email (not specified)"
                st.session_state.outreach_log[pkey] = {
                    "founder": person["name"],
                    "company": person["company"],
                    "status": "Sent (Test)",
                    "date": date.today().isoformat(),
                    "match_score": match_info["total"],
                    "subject": edited_subject,
                    "body": edited_body,
                }
                st.success(f"Simulated only for {target_email} — no real email sent")


# ------------------------------------------------------------------------------
# PAGE 5 - TRACK OUTREACH
# ------------------------------------------------------------------------------
elif current_page == "Track Outreach":
    st.title("Track Outreach")
    st.markdown(
        '<div class="page-subtitle">Monitor drafted and test-sent emails across all 35 startup founders and update statuses manually.</div>',
        unsafe_allow_html=True,
    )

    user_prof = st.session_state.user_profile
    rows = []
    for person in STARTUPS_DB:
        pkey = person_key(person)
        log_entry = st.session_state.outreach_log.get(pkey, {})
        status = log_entry.get("status", "Not Contacted")
        if status not in STATUS_OPTIONS:
            status = "Not Contacted"

        if "match_score" in log_entry:
            score_val = log_entry["match_score"]
        elif user_prof:
            score_val = calculate_match_score(user_prof, person)["total"]
        else:
            score_val = None

        rows.append(
            {
                "_key": pkey,
                "Founder": person["name"],
                "Company": person["company"],
                "Status": status,
                "Date": log_entry.get("date", "—"),
                "Match Score": f"{score_val}%" if score_val is not None else "—",
                "Email Subject": log_entry.get("subject", "—"),
            }
        )

    total_people = len(rows)
    drafted_count = sum(1 for r in rows if r["Status"] == "Drafted")
    sent_count = sum(1 for r in rows if r["Status"] == "Sent (Test)")
    replied_count = sum(1 for r in rows if r["Status"] == "Replied")

    m1, m2, m3, m4 = st.columns(4)
    for col, label, val in [
        (m1, "Total People", total_people),
        (m2, "Drafted", drafted_count),
        (m3, "Sent (Test)", sent_count),
        (m4, "Replied", replied_count),
    ]:
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{val}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("## Outreach Log")
    st.markdown(
        '<div class="muted" style="margin-bottom:0.5rem;">Click any Status cell to change it, then click Save Status Changes.</div>',
        unsafe_allow_html=True,
    )

    display_columns = ["Founder", "Company", "Status", "Date", "Match Score", "Email Subject"]
    table_data = [{k: r[k] for k in display_columns} for r in rows]

    edited_rows = st.data_editor(
        table_data,
        column_config={
            "Founder": st.column_config.TextColumn(disabled=True),
            "Company": st.column_config.TextColumn(disabled=True),
            "Status": st.column_config.SelectboxColumn(
                "Status",
                options=STATUS_OPTIONS,
                required=True,
            ),
            "Date": st.column_config.TextColumn(disabled=True),
            "Match Score": st.column_config.TextColumn(disabled=True),
            "Email Subject": st.column_config.TextColumn(disabled=True),
        },
        use_container_width=True,
        hide_index=True,
        num_rows="fixed",
        key="outreach_table_editor",
    )

    if st.button("Save Status Changes", type="primary"):
        updated_count = 0
        for orig, edited in zip(rows, edited_rows):
            pkey = orig["_key"]
            new_status = edited["Status"]
            old_status = orig["Status"]
            if new_status != old_status:
                existing = st.session_state.outreach_log.get(pkey, {})
                score_num = existing.get("match_score")
                if score_num is None and user_prof:
                    idx = get_person_index_by_key(pkey)
                    score_num = calculate_match_score(user_prof, STARTUPS_DB[idx])["total"]
                st.session_state.outreach_log[pkey] = {
                    "founder": orig["Founder"],
                    "company": orig["Company"],
                    "status": new_status,
                    "date": date.today().isoformat() if new_status != "Not Contacted" else "—",
                    **({"match_score": score_num} if score_num is not None else {}),
                    "subject": existing.get("subject", "—"),
                    "body": existing.get("body", ""),
                }
                updated_count += 1
        if updated_count:
            st.success(f"Saved {updated_count} status update(s).")
            st.rerun()
        else:
            st.info("No status changes to save.")

    st.markdown("## Status Breakdown")
    status_counts = {
        status: sum(1 for r in rows if r["Status"] == status)
        for status in STATUS_OPTIONS
    }
    st.bar_chart(status_counts, color="#0F766E")
