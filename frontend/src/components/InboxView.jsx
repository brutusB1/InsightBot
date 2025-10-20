import React, { useState, useEffect } from 'react'
import axios from 'axios'

export default function InboxView() {
  const [emails, setEmails] = useState([])
  const [loading, setLoading] = useState(false)
  const [selectedProvider, setSelectedProvider] = useState('gmail')
  const [filterPriority, setFilterPriority] = useState('all')
  const [scanning, setScanning] = useState(false)

  const fetchEmails = async () => {
    setLoading(true)
    try {
      const response = await axios.post('/api/email/fetch', {
        provider: selectedProvider,
        limit: 20
      })
      setEmails(response.data.emails || [])
    } catch (error) {
      console.error('Error fetching emails:', error)
      alert('Failed to fetch emails. Make sure OAuth is configured.')
    } finally {
      setLoading(false)
    }
  }

  const scanInbox = async () => {
    setScanning(true)
    try {
      const response = await axios.post('/api/agents/email', {
        task: 'scan inbox and analyze',
        context: { provider: selectedProvider }
      })
      alert('Inbox scan complete!')
      console.log('Scan results:', response.data)
    } catch (error) {
      console.error('Scan error:', error)
    } finally {
      setScanning(false)
    }
  }

  const mockEmails = [
    {
      id: 1,
      sender_name: 'John Smith',
      sender_email: 'john@example.com',
      subject: 'Re: Partnership Opportunity',
      body_text: 'Thanks for reaching out. I\'d love to discuss this further...',
      received_at: '2024-01-15T10:30:00Z',
      priority: 'high',
      category: 'sales_opportunity',
      opportunity_score: 85,
      is_read: false
    },
    {
      id: 2,
      sender_name: 'Sarah Johnson',
      sender_email: 'sarah@company.com',
      subject: 'Question about your product',
      body_text: 'I saw your demo and I\'m interested in learning more...',
      received_at: '2024-01-15T09:15:00Z',
      priority: 'medium',
      category: 'sales_opportunity',
      opportunity_score: 65,
      is_read: false
    },
    {
      id: 3,
      sender_name: 'Newsletter',
      sender_email: 'news@newsletter.com',
      subject: 'Your weekly digest',
      body_text: 'Here are this week\'s top stories...',
      received_at: '2024-01-15T08:00:00Z',
      priority: 'low',
      category: 'newsletter',
      opportunity_score: 10,
      is_read: true
    }
  ]

  const displayEmails = emails.length > 0 ? emails : mockEmails

  const filteredEmails = filterPriority === 'all'
    ? displayEmails
    : displayEmails.filter(e => e.priority === filterPriority)

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">Intelligent Inbox</h2>
            <p className="text-gray-600">AI-powered email analysis and prioritization</p>
          </div>

          <button
            onClick={scanInbox}
            disabled={scanning}
            className="px-4 py-2 bg-purple-600 text-white font-medium rounded-lg hover:bg-purple-700 disabled:bg-gray-300 transition flex items-center space-x-2"
          >
            <span>{scanning ? 'Scanning...' : 'Scan Inbox'}</span>
            <span>🔍</span>
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Email Provider
            </label>
            <select
              value={selectedProvider}
              onChange={(e) => setSelectedProvider(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="gmail">Gmail</option>
              <option value="outlook">Outlook / Microsoft 365</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Priority Filter
            </label>
            <select
              value={filterPriority}
              onChange={(e) => setFilterPriority(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="all">All Priorities</option>
              <option value="high">High Priority</option>
              <option value="medium">Medium Priority</option>
              <option value="low">Low Priority</option>
              <option value="spam">Spam</option>
            </select>
          </div>
        </div>

        <button
          onClick={fetchEmails}
          disabled={loading}
          className="mt-4 px-4 py-2 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 disabled:bg-gray-300 transition"
        >
          {loading ? 'Loading...' : 'Fetch Emails'}
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatBox label="High Priority" value={displayEmails.filter(e => e.priority === 'high').length} color="red" />
        <StatBox label="Opportunities" value={displayEmails.filter(e => e.category === 'sales_opportunity').length} color="green" />
        <StatBox label="Unread" value={displayEmails.filter(e => !e.is_read).length} color="blue" />
        <StatBox label="Total" value={displayEmails.length} color="gray" />
      </div>

      {/* Emails List */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">
            Emails ({filteredEmails.length})
          </h3>
        </div>

        {loading ? (
          <div className="p-12 text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
            <p className="mt-4 text-gray-600">Loading emails...</p>
          </div>
        ) : filteredEmails.length === 0 ? (
          <div className="p-12 text-center">
            <p className="text-gray-500">No emails found matching the filter.</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {filteredEmails.map((email) => (
              <EmailCard key={email.id} email={email} />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function EmailCard({ email }) {
  const [expanded, setExpanded] = useState(false)

  const priorityColors = {
    high: 'bg-red-100 text-red-800',
    medium: 'bg-yellow-100 text-yellow-800',
    low: 'bg-green-100 text-green-800',
    spam: 'bg-gray-100 text-gray-800'
  }

  const categoryIcons = {
    sales_opportunity: '🎯',
    support_request: '❓',
    follow_up: '↩️',
    newsletter: '📰',
    spam: '🗑️',
    other: '📧'
  }

  return (
    <div className={`p-6 hover:bg-gray-50 transition ${!email.is_read ? 'bg-blue-50' : ''}`}>
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center space-x-3 mb-2">
            <div className="w-10 h-10 bg-gradient-to-br from-purple-400 to-pink-500 rounded-full flex items-center justify-center text-white font-bold">
              {email.sender_name?.[0]?.toUpperCase() || '?'}
            </div>

            <div className="flex-1">
              <div className="flex items-center space-x-2">
                <span className="font-semibold text-gray-900">{email.sender_name}</span>
                <span className={`px-2 py-0.5 text-xs font-medium rounded ${priorityColors[email.priority || 'low']}`}>
                  {email.priority || 'low'}
                </span>
                {email.category && (
                  <span className="text-lg">
                    {categoryIcons[email.category] || '📧'}
                  </span>
                )}
              </div>
              <p className="text-sm text-gray-500">{email.sender_email}</p>
            </div>

            {email.opportunity_score >= 70 && (
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">{email.opportunity_score}</div>
                <div className="text-xs text-gray-500">Score</div>
              </div>
            )}
          </div>

          <h4 className={`text-base mb-2 ${!email.is_read ? 'font-bold text-gray-900' : 'font-medium text-gray-700'}`}>
            {email.subject}
          </h4>

          <p className="text-sm text-gray-600 line-clamp-2">
            {email.body_text}
          </p>

          {expanded && (
            <div className="mt-4 p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-700 whitespace-pre-wrap">{email.body_text}</p>
            </div>
          )}

          <div className="flex items-center space-x-4 mt-3 text-xs text-gray-500">
            <span>
              {new Date(email.received_at).toLocaleString()}
            </span>
            {email.category && (
              <span className="capitalize">
                {email.category.replace('_', ' ')}
              </span>
            )}
          </div>
        </div>

        <div className="flex flex-col space-y-2 ml-4">
          <button
            onClick={() => setExpanded(!expanded)}
            className="px-3 py-1 text-sm text-blue-600 hover:bg-blue-50 rounded transition"
          >
            {expanded ? 'Less' : 'Read'}
          </button>
          <button className="px-3 py-1 text-sm text-green-600 hover:bg-green-50 rounded transition">
            Reply
          </button>
          <button className="px-3 py-1 text-sm text-gray-600 hover:bg-gray-100 rounded transition">
            Archive
          </button>
        </div>
      </div>
    </div>
  )
}

function StatBox({ label, value, color }) {
  const colors = {
    red: 'bg-red-50 text-red-600 border-red-200',
    green: 'bg-green-50 text-green-600 border-green-200',
    blue: 'bg-blue-50 text-blue-600 border-blue-200',
    gray: 'bg-gray-50 text-gray-600 border-gray-200'
  }

  return (
    <div className={`border rounded-lg p-4 ${colors[color]}`}>
      <div className="text-2xl font-bold">{value}</div>
      <div className="text-sm font-medium">{label}</div>
    </div>
  )
}
