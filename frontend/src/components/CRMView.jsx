import React, { useState, useEffect } from 'react'
import axios from 'axios'

export default function CRMView() {
  const [contacts, setContacts] = useState([])
  const [loading, setLoading] = useState(false)
  const [selectedCRM, setSelectedCRM] = useState('all')
  const [searchEmail, setSearchEmail] = useState('')
  const [syncing, setSyncing] = useState(false)

  useEffect(() => {
    fetchContacts()
  }, [selectedCRM])

  const fetchContacts = async () => {
    setLoading(true)
    try {
      const response = await axios.get('/api/crm/contacts', {
        params: {
          crm: selectedCRM === 'all' ? null : selectedCRM,
          limit: 20
        }
      })
      setContacts(response.data.contacts || [])
    } catch (error) {
      console.error('Error fetching contacts:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSync = async () => {
    setSyncing(true)
    try {
      await axios.post('/api/crm/sync', {
        crm: selectedCRM === 'all' ? null : selectedCRM
      })
      alert('Sync completed successfully!')
      fetchContacts()
    } catch (error) {
      console.error('Sync error:', error)
      alert('Sync failed: ' + (error.response?.data?.detail || error.message))
    } finally {
      setSyncing(false)
    }
  }

  const handleSearch = async () => {
    if (!searchEmail.trim()) return

    setLoading(true)
    try {
      const response = await axios.post('/api/crm/contacts/search', {
        email: searchEmail,
        crm: selectedCRM === 'all' ? null : selectedCRM
      })

      if (response.data.contact) {
        setContacts([response.data.contact])
      } else {
        alert('Contact not found')
        setContacts([])
      }
    } catch (error) {
      console.error('Search error:', error)
      alert('Search failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">CRM Contacts</h2>
            <p className="text-gray-600">View and manage contacts from all your CRMs</p>
          </div>

          <button
            onClick={handleSync}
            disabled={syncing}
            className="px-4 py-2 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 disabled:bg-gray-300 transition flex items-center space-x-2"
          >
            <span>{syncing ? 'Syncing...' : 'Sync CRMs'}</span>
            <span>🔄</span>
          </button>
        </div>
      </div>

      {/* Filters and Search */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* CRM Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              CRM Source
            </label>
            <select
              value={selectedCRM}
              onChange={(e) => setSelectedCRM(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="all">All CRMs</option>
              <option value="hubspot">HubSpot</option>
              <option value="attio">Attio</option>
              <option value="salesforce">Salesforce</option>
            </select>
          </div>

          {/* Email Search */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Search by Email
            </label>
            <div className="flex space-x-2">
              <input
                type="email"
                value={searchEmail}
                onChange={(e) => setSearchEmail(e.target.value)}
                placeholder="user@example.com"
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              />
              <button
                onClick={handleSearch}
                className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition"
              >
                Search
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Contacts List */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">
            Contacts ({contacts.length})
          </h3>
        </div>

        {loading ? (
          <div className="p-12 text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
            <p className="mt-4 text-gray-600">Loading contacts...</p>
          </div>
        ) : contacts.length === 0 ? (
          <div className="p-12 text-center">
            <p className="text-gray-500">No contacts found. Try syncing your CRM.</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {contacts.map((contact, index) => (
              <ContactCard key={index} contact={contact} />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function ContactCard({ contact }) {
  const [expanded, setExpanded] = useState(false)

  return (
    <div className="p-6 hover:bg-gray-50 transition">
      <div className="flex items-start justify-between">
        <div className="flex items-start space-x-4 flex-1">
          {/* Avatar */}
          <div className="w-12 h-12 bg-gradient-to-br from-blue-400 to-purple-500 rounded-full flex items-center justify-center text-white font-bold text-lg">
            {(contact.first_name?.[0] || contact.email?.[0] || '?').toUpperCase()}
          </div>

          {/* Contact Info */}
          <div className="flex-1">
            <div className="flex items-center space-x-3">
              <h4 className="text-lg font-semibold text-gray-900">
                {contact.first_name} {contact.last_name}
              </h4>
              <span className="px-2 py-1 text-xs font-medium bg-blue-100 text-blue-800 rounded">
                {contact.crm_provider}
              </span>
            </div>

            {contact.title && contact.company && (
              <p className="text-sm text-gray-600 mt-1">
                {contact.title} at {contact.company}
              </p>
            )}

            <div className="flex items-center space-x-4 mt-2 text-sm text-gray-500">
              {contact.email && (
                <span className="flex items-center">
                  📧 {contact.email}
                </span>
              )}
              {contact.phone && (
                <span className="flex items-center">
                  📞 {contact.phone}
                </span>
              )}
            </div>

            {/* Expanded Details */}
            {expanded && (
              <div className="mt-4 p-4 bg-gray-50 rounded-lg space-y-2 text-sm">
                {contact.linkedin_url && (
                  <div>
                    <span className="font-medium">LinkedIn:</span>{' '}
                    <a href={contact.linkedin_url} target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:underline">
                      Profile
                    </a>
                  </div>
                )}
                {contact.website && (
                  <div>
                    <span className="font-medium">Website:</span>{' '}
                    <a href={contact.website} target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:underline">
                      {contact.website}
                    </a>
                  </div>
                )}
                <div>
                  <span className="font-medium">External ID:</span> {contact.external_id}
                </div>
                {contact.created_at && (
                  <div>
                    <span className="font-medium">Created:</span> {new Date(contact.created_at).toLocaleDateString()}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Actions */}
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setExpanded(!expanded)}
            className="px-3 py-1 text-sm text-blue-600 hover:bg-blue-50 rounded transition"
          >
            {expanded ? 'Less' : 'More'}
          </button>
          <button className="px-3 py-1 text-sm text-gray-600 hover:bg-gray-100 rounded transition">
            Enrich
          </button>
          <button className="px-3 py-1 text-sm text-green-600 hover:bg-green-50 rounded transition">
            Message
          </button>
        </div>
      </div>
    </div>
  )
}
