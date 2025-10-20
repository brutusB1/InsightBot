import React, { useState } from 'react'
import axios from 'axios'

export default function AgentOrchestrator() {
  const [request, setRequest] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [agentActivity, setAgentActivity] = useState([])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!request.trim()) return

    setLoading(true)
    setResult(null)

    try {
      const response = await axios.post('/api/agents/orchestrate', {
        request: request
      })

      setResult(response.data)

      // Add to activity log
      setAgentActivity(prev => [
        {
          id: Date.now(),
          request: request,
          result: response.data,
          timestamp: new Date().toLocaleTimeString()
        },
        ...prev
      ])
    } catch (error) {
      console.error('Orchestration error:', error)
      setResult({
        error: error.response?.data?.detail || 'Failed to process request'
      })
    } finally {
      setLoading(false)
    }
  }

  const exampleRequests = [
    "Get the latest 10 contacts from HubSpot",
    "Scan my inbox and find high-priority emails",
    "Generate an outreach message for John Doe at Acme Corp",
    "Enrich contact data for jane@example.com",
    "Find sales opportunities in my recent emails"
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Agent Orchestrator</h2>
        <p className="text-gray-600">
          Ask anything and the orchestrator will coordinate the right agents to get the job done.
        </p>
      </div>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow p-6">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              What would you like to do?
            </label>
            <textarea
              value={request}
              onChange={(e) => setRequest(e.target.value)}
              placeholder="E.g., Get my latest contacts from HubSpot and generate personalized outreach messages..."
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              rows={4}
            />
          </div>

          <div className="flex items-center justify-between">
            <button
              type="submit"
              disabled={loading || !request.trim()}
              className="px-6 py-3 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition"
            >
              {loading ? 'Processing...' : 'Execute'}
            </button>

            {request && (
              <button
                type="button"
                onClick={() => setRequest('')}
                className="px-4 py-2 text-gray-600 hover:text-gray-900"
              >
                Clear
              </button>
            )}
          </div>
        </form>

        {/* Example Requests */}
        <div className="mt-6">
          <p className="text-sm font-medium text-gray-700 mb-3">Example requests:</p>
          <div className="flex flex-wrap gap-2">
            {exampleRequests.map((example, index) => (
              <button
                key={index}
                onClick={() => setRequest(example)}
                className="px-3 py-1 text-sm bg-gray-100 text-gray-700 rounded-full hover:bg-gray-200 transition"
              >
                {example}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Result Display */}
      {result && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Result</h3>
          {result.error ? (
            <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-red-800">{result.error}</p>
            </div>
          ) : (
            <div className="p-4 bg-gray-50 rounded-lg">
              <pre className="text-sm text-gray-800 whitespace-pre-wrap font-mono">
                {JSON.stringify(result, null, 2)}
              </pre>
            </div>
          )}
        </div>
      )}

      {/* Agent Activity Log */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Activity Log</h3>

        {agentActivity.length === 0 ? (
          <p className="text-gray-500 text-center py-8">
            No activity yet. Submit a request to see it here.
          </p>
        ) : (
          <div className="space-y-4">
            {agentActivity.map(activity => (
              <div key={activity.id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-start justify-between mb-2">
                  <p className="text-sm font-medium text-gray-900">{activity.request}</p>
                  <span className="text-xs text-gray-500">{activity.timestamp}</span>
                </div>
                <div className="mt-2 p-3 bg-gray-50 rounded text-xs">
                  <pre className="text-gray-700 whitespace-pre-wrap">
                    {JSON.stringify(activity.result, null, 2)}
                  </pre>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Workflow Visualization Placeholder */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Workflow Visualization</h3>
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center">
          <div className="text-gray-400 mb-4">
            <svg className="mx-auto h-16 w-16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <p className="text-gray-500">
            Visual workflow diagram will appear here when agents are processing tasks
          </p>
          <p className="text-sm text-gray-400 mt-2">
            (Integration with React Flow for interactive agent workflow visualization)
          </p>
        </div>
      </div>
    </div>
  )
}
