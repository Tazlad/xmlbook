#!/usr/bin/env python3
"""
XML Phonebook Application for Grandstream Phones
Provides HTTP endpoints for XML addressbook and web UI for management
"""

from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS
import json
import os
from datetime import datetime
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom

app = Flask(__name__)
CORS(app)

# Data storage file
DATA_FILE = 'contacts.json'

def load_contacts():
    """Load contacts from JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return []

def save_contacts(contacts):
    """Save contacts to JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump(contacts, f, indent=2)

def generate_grandstream_xml(contacts):
    """
    Generate XML in Grandstream-compatible format

    Grandstream format:
    <AddressBook>
      <Contact>
        <FirstName>John</FirstName>
        <LastName>Doe</LastName>
        <Phone>
          <phonenumber>1234567890</phonenumber>
          <accountindex>0</accountindex>
        </Phone>
        <Primary>1</Primary>
      </Contact>
    </AddressBook>
    """
    root = Element('AddressBook')

    for contact in contacts:
        contact_elem = SubElement(root, 'Contact')

        # Add name fields
        first_name = SubElement(contact_elem, 'FirstName')
        first_name.text = contact.get('firstName', '')

        last_name = SubElement(contact_elem, 'LastName')
        last_name.text = contact.get('lastName', '')

        # Add phone number
        phone_elem = SubElement(contact_elem, 'Phone')
        phone_number = SubElement(phone_elem, 'phonenumber')
        phone_number.text = contact.get('phone', '')

        account_index = SubElement(phone_elem, 'accountindex')
        account_index.text = str(contact.get('accountIndex', 0))

        # Add optional fields
        if contact.get('mobile'):
            mobile_elem = SubElement(contact_elem, 'Mobile')
            mobile_number = SubElement(mobile_elem, 'phonenumber')
            mobile_number.text = contact['mobile']
            mobile_account = SubElement(mobile_elem, 'accountindex')
            mobile_account.text = '0'

        if contact.get('company'):
            company = SubElement(contact_elem, 'Company')
            company.text = contact['company']

        # Mark as primary contact
        primary = SubElement(contact_elem, 'Primary')
        primary.text = '1'

    # Pretty print XML
    rough_string = tostring(root, encoding='utf-8')
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent='  ', encoding='UTF-8')

@app.route('/')
def index():
    """Serve the web UI"""
    return render_template('index.html')

@app.route('/phonebook.xml')
def phonebook_xml():
    """Serve XML phonebook for Grandstream phones"""
    contacts = load_contacts()
    xml_data = generate_grandstream_xml(contacts)
    return Response(xml_data, mimetype='application/xml')

@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    """Get all contacts"""
    contacts = load_contacts()
    return jsonify(contacts)

@app.route('/api/contacts', methods=['POST'])
def add_contact():
    """Add a new contact"""
    contacts = load_contacts()
    new_contact = request.json

    # Generate ID
    new_contact['id'] = max([c.get('id', 0) for c in contacts], default=0) + 1
    new_contact['createdAt'] = datetime.now().isoformat()

    contacts.append(new_contact)
    save_contacts(contacts)

    return jsonify(new_contact), 201

@app.route('/api/contacts/<int:contact_id>', methods=['PUT'])
def update_contact(contact_id):
    """Update an existing contact"""
    contacts = load_contacts()
    updated_data = request.json

    for i, contact in enumerate(contacts):
        if contact.get('id') == contact_id:
            contacts[i] = {**contact, **updated_data, 'id': contact_id}
            contacts[i]['updatedAt'] = datetime.now().isoformat()
            save_contacts(contacts)
            return jsonify(contacts[i])

    return jsonify({'error': 'Contact not found'}), 404

@app.route('/api/contacts/<int:contact_id>', methods=['DELETE'])
def delete_contact(contact_id):
    """Delete a contact"""
    contacts = load_contacts()
    contacts = [c for c in contacts if c.get('id') != contact_id]
    save_contacts(contacts)

    return jsonify({'success': True})

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    # Create templates and static directories if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)

    app.run(host='0.0.0.0', port=8080, debug=True)
