import React, { useState } from 'react'
import axios from 'axios'

export default function MessageComposer() {
  const [messageType, setMessageType] = useState('outreach')
  const [contactData, setContactData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    company: '',
    title: ''
  })
  const [tone, setTone] = useState('professional')
  const [context, setContext] = useState('')
  const [generatedMessage, setGeneratedMessage] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleInputChange = (field, value) => {
    setContactData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const generateMessage = async () => {
    if (!contactData.email || !contactData.first_name) {
      alert('Please provide at least a name and email')
      return
    }

    setLoading(true)
    setGeneratedMessage(null)

    try {
      let response
      const additionalContext = context ? { value_prop: context } : {}

      if (messageType === 'outreach') {
        response = await axios.post('/api/messages/generate/outreach', {
          contact_data: contactData,
          context: additionalContext,
          tone: tone
        })
      } else if (messageType === 'followup') {
        response = await axios.post('/api/messages/generate/followup', {
          contact_data: contactData,
          previous_message: context || 'Previous outreach email',
          context: additionalContext
        })
      }

      setGeneratedMessage(response.data)
    } catch (error) {
      console.error('Message generation error:', error)
      alert('Failed to generate message: ' + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
    }
  }

  const exampleContacts = [
    {
      first_name: 'John',
      last_name: 'Smith',
      email: 'john@acmecorp.com',
      company: 'Acme Corp',
      title: 'VP of Sales'
    },
    {
      first_name: 'Sarah',
      last_name: 'Johnson',
      email: 'sarah@techstart.io',
      company: 'TechStart',
      title: 'Founder & CEO'
    }
  ]

  const loadExample = (example) => {
    setContactData(example)
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">AI Message Composer</h2>
        <p className="text-gray-600">
          Generate personalized, high-quality messages with AI assistance
        </p>
      </div>

      {/* Configuration */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left Column - Input Form */}
        <div className="space-y-6">
          {/* Message Type */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Message Type</h3>
            <div className="flex space-x-4">
              <button
                onClick={() => setMessageType('outreach')}
                className={`flex-1 py-3 px-4 rounded-lg font-medium transition ${
                  messageType === 'outreach'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                Outreach
              </button>
              <button
                onClick={() => setMessageType('followup')}
                className={`flex-1 py-3 px-4 rounded-lg font-medium transition ${
                  messageType === 'followup'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                Follow-up
              </button>
            </div>
          </div>

          {/* Contact Information */}
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Contact Information</h3>
              <div className="relative group">
                <button className="text-sm text-blue-600 hover:text-blue-700">
                  Load Example
                </button>
                <div className="hidden group-hover:block absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-gray-200 z-10">
                  {exampleContacts.map((example, index) => (
                    <button
                      key={index}
                      onClick={() => loadExample(example)}
                      className="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                    >
                      {example.first_name} {example.last_name}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    First Name *
                  </label>
                  <input
                    type="text"
                    value={contactData.first_name}
                    onChange={(e) => handleInputChange('first_name', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Last Name
                  </label>
                  <input
                    type="text"
                    value={contactData.last_name}
                    onChange={(e) => handleInputChange('last_name', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Email *
                </label>
                <input
                  type="email"
                  value={contactData.email}
                  onChange={(e) => handleInputChange('email', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Company
                </label>
                <input
                  type="text"
                  value={contactData.company}
                  onChange={(e) => handleInputChange('company', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Title
                </label>
                <input
                  type="text"
                  value={contactData.title}
                  onChange={(e) => handleInputChange('title', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>
          </div>

          {/* Settings */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Settings</h3>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Tone
                </label>
                <select
                  value={tone}
                  onChange={(e) => setTone(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="professional">Professional</option>
                  <option value="casual">Casual</option>
                  <option value="friendly">Friendly</option>
                  <option value="formal">Formal</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {messageType === 'followup' ? 'Previous Message' : 'Additional Context / Value Prop'}
                </label>
                <textarea
                  value={context}
                  onChange={(e) => setContext(e.target.value)}
                  placeholder={messageType === 'followup'
                    ? 'Paste the previous message here...'
                    : 'E.g., We help companies reduce costs by 30%...'
                  }
                  rows={4}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>

            <button
              onClick={generateMessage}
              disabled={loading}
              className="w-full mt-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold rounded-lg hover:from-blue-700 hover:to-purple-700 disabled:from-gray-300 disabled:to-gray-400 disabled:cursor-not-allowed transition"
            >
              {loading ? 'Generating...' : 'Generate Message 🚀'}
            </button>
          </div>
        </div>

        {/* Right Column - Generated Message */}
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Generated Message</h3>

            {loading && (
              <div className="text-center py-12">
                <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
                <p className="mt-4 text-gray-600">Crafting your perfect message...</p>
              </div>
            )}

            {!loading && !generatedMessage && (
              <div className="text-center py-12">
                <div className="text-6xl mb-4">✍️</div>
                <p className="text-gray-500">
                  Fill in the contact details and click "Generate Message" to see AI-crafted content here
                </p>
              </div>
            )}

            {!loading && generatedMessage && (
              <div className="space-y-4">
                {/* Display the generated message */}
                <div className="p-4 bg-gray-50 rounded-lg">
                  <pre className="text-sm text-gray-800 whitespace-pre-wrap font-sans">
                    {typeof generatedMessage.generated_message === 'string'
                      ? generatedMessage.generated_message
                      : JSON.stringify(generatedMessage, null, 2)}
                  </pre>
                </div>

                {/* Action Buttons */}
                <div className="flex space-x-3">
                  <button
                    onClick={() => navigator.clipboard.writeText(
                      typeof generatedMessage.generated_message === 'string'
                        ? generatedMessage.generated_message
                        : JSON.stringify(generatedMessage, null, 2)
                    )}
                    className="flex-1 py-2 px-4 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
                  >
                    📋 Copy
                  </button>
                  <button
                    onClick={generateMessage}
                    className="flex-1 py-2 px-4 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition"
                  >
                    🔄 Regenerate
                  </button>
                </div>

                <div className="pt-4 border-t border-gray-200">
                  <p className="text-xs text-gray-500">
                    💡 Tip: Always review and personalize AI-generated messages before sending
                  </p>
                </div>
              </div>
            )}
          </div>

          {/* Tips */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
            <h4 className="font-semibold text-blue-900 mb-3">Tips for Better Messages</h4>
            <ul className="space-y-2 text-sm text-blue-800">
              <li className="flex items-start">
                <span className="mr-2">•</span>
                <span>Provide company and title for better personalization</span>
              </li>
              <li className="flex items-start">
                <span className="mr-2">•</span>
                <span>Add specific context about your value proposition</span>
              </li>
              <li className="flex items-start">
                <span className="mr-2">•</span>
                <span>Choose the tone that matches your brand</span>
              </li>
              <li className="flex items-start">
                <span className="mr-2">•</span>
                <span>Review and edit the message to add your personal touch</span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
