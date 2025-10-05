from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import random
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

class ArticlearnerChatbot:
    def __init__(self):
        self.contact_info = {
            'email': 'support@articlearner.com',
            'phone': '+1 (555) 123-4567',
            'address': '123 Education Street, Learning City, LC 12345',
            'office_hours': 'Monday - Friday: 9:00 AM - 6:00 PM',
            'social_media': {
                'twitter': '@Articlearner',
                'linkedin': 'Articlearner Official',
                'facebook': 'Articlearner Education'
            }
        }
        
        self.faq_keywords = {
            'contact': ['contact', 'email', 'phone', 'address', 'call', 'reach', 'get in touch'],
            'courses': ['course', 'program', 'learn', 'study', 'education', 'training'],
            'pricing': ['price', 'cost', 'fee', 'payment', 'subscription', 'plan'],
            'technical': ['technical', 'issue', 'problem', 'bug', 'error', 'not working'],
            'account': ['account', 'login', 'signup', 'register', 'password', 'profile'],
            'careers': ['career', 'job', 'work', 'hire', 'recruitment', 'opportunity']
        }
        
        self.responses = {
            'greeting': [
                "Hello! Welcome to Articlearner! How can I assist you today?",
                "Hi there! I'm Articlearner Assistant. What can I help you with?",
                "Welcome to Articlearner! I'm here to help you with any questions."
            ],
            'contact': [
                f"Here's our contact information:\n📧 Email: {self.contact_info['email']}\n📞 Phone: {self.contact_info['phone']}\n🏢 Address: {self.contact_info['address']}\n⏰ Office Hours: {self.contact_info['office_hours']}",
                f"You can reach us at:\nEmail: {self.contact_info['email']}\nPhone: {self.contact_info['phone']}\nWe're available {self.contact_info['office_hours']}",
                f"Contact details:\n• Email: {self.contact_info['email']}\n• Phone: {self.contact_info['phone']}\n• Address: {self.contact_info['address']}"
            ],
            'courses': [
                "We offer various courses in programming, data science, and web development. Which specific area are you interested in?",
                "Articlearner provides courses in multiple domains including AI, ML, and full-stack development. Would you like to know about a specific course?",
                "Our courses range from beginner to advanced levels. Are you looking for programming, data science, or design courses?"
            ],
            'pricing': [
                "We have flexible pricing plans starting from $19/month. Would you like to know about our monthly or yearly subscriptions?",
                "Our pricing varies based on the course and subscription type. Basic plans start at $19/month with premium features available.",
                "We offer different pricing tiers to suit your needs. Would you like details about individual courses or subscription plans?"
            ],
            'technical': [
                "I'm sorry you're experiencing technical issues. Please email our support team at support@articlearner.com for immediate assistance.",
                "For technical support, please contact our team at support@articlearner.com with details about the issue you're facing.",
                "Technical problems? Reach out to our support team at support@articlearner.com and we'll help you resolve it quickly."
            ],
            'account': [
                "For account-related issues, you can reset your password or contact support. Would you like help with login or registration?",
                "Account problems? Visit our login page or contact support for assistance with password reset or account recovery.",
                "Having trouble with your account? We can help with login issues, password reset, or registration problems."
            ],
            'careers': [
                "Interested in joining Articlearner? Please check our careers page or send your resume to careers@articlearner.com",
                "We're always looking for talented people! Visit our careers section or email careers@articlearner.com for opportunities.",
                "Career opportunities at Articlearner are listed on our website. You can also send your CV to careers@articlearner.com"
            ],
            'fallback': [
                "I'm not sure I understand. Could you please rephrase your question?",
                "I want to make sure I help you correctly. Could you provide more details?",
                "I'm still learning! Could you try asking in a different way?",
                "Let me connect you with better information. What specific aspect are you interested in?"
            ]
        }

    def analyze_intent(self, user_input):
        """Analyze user input to determine intent"""
        input_lower = user_input.lower()
        
        # Check for greeting
        if any(word in input_lower for word in ['hello', 'hi', 'hey', 'greetings']):
            return 'greeting'
        
        # Check for contact-related queries
        if any(word in input_lower for word in self.faq_keywords['contact']):
            return 'contact'
        
        # Check for course-related queries
        if any(word in input_lower for word in self.faq_keywords['courses']):
            return 'courses'
        
        # Check for pricing queries
        if any(word in input_lower for word in self.faq_keywords['pricing']):
            return 'pricing'
        
        # Check for technical issues
        if any(word in input_lower for word in self.faq_keywords['technical']):
            return 'technical'
        
        # Check for account issues
        if any(word in input_lower for word in self.faq_keywords['account']):
            return 'account'
        
        # Check for career queries
        if any(word in input_lower for word in self.faq_keywords['careers']):
            return 'careers'
        
        return 'fallback'

    def generate_response(self, user_input):
        """Generate response based on user intent"""
        intent = self.analyze_intent(user_input)
        response = random.choice(self.responses[intent])
        
        return {
            'message': response,
            'intent': intent,
            'timestamp': datetime.now().strftime("%H:%M:%S")
        }

# Initialize chatbot
chatbot = ArticlearnerChatbot()

@app.route('/')
def home():
    return render_template('index.html')
    

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_input = data.get('message', '')
    
    if not user_input:
        return jsonify({'error': 'No message provided'}), 400
    
    response = chatbot.generate_response(user_input)
    
    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True, port=5000)