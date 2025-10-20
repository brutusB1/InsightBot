import React, { useState, useEffect } from 'react'
import axios from 'axios'

export default function Dashboard() {
  const [stats, setStats] = useState({
    totalContacts: 0,
    newThisWeek: 0,
    emailsProcessed: 0,
    opportunities: 0
  })

  const [recentActivity, setRecentActivity] = useState([])

  useEffect(() => {
    // Fetch dashboard data
    // This is mock data - in production, fetch from API
    setStats({
      totalContacts: 1247,
      newThisWeek: 34,
      emailsProcessed: 892,
      opportunities: 23
    })

    setRecentActivity([
      { id: 1, type: 'crm', message: 'Synced 50 contacts from HubSpot', time: '5 min ago', agent: 'CRM Agent' },
      { id: 2, type: 'email', message: 'Found 3 high-priority emails', time: '12 min ago', agent: 'Email Agent' },
      { id: 3, type: 'research', message: 'Enriched 10 contact profiles', time: '25 min ago', agent: 'Research Agent' },
      { id: 4, type: 'message', message: 'Generated 5 outreach messages', time: '1 hour ago', agent: 'Message Agent' },
    ])
  }, [])

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg shadow-lg p-8 text-white">
        <h2 className="text-3xl font-bold mb-2">Welcome to InsightBot</h2>
        <p className="text-blue-100 text-lg">
          Your AI-powered multi-agent system for CRM integration and intelligent inbox management
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Contacts"
          value={stats.totalContacts}
          icon="👥"
          color="blue"
        />
        <StatCard
          title="New This Week"
          value={stats.newThisWeek}
          icon="✨"
          color="green"
        />
        <StatCard
          title="Emails Processed"
          value={stats.emailsProcessed}
          icon="📧"
          color="purple"
        />
        <StatCard
          title="Opportunities"
          value={stats.opportunities}
          icon="🎯"
          color="orange"
        />
      </div>

      {/* Agent Status */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Agent Status</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          <AgentStatusCard name="Orchestrator" status="active" />
          <AgentStatusCard name="CRM Agent" status="active" />
          <AgentStatusCard name="Email Agent" status="active" />
          <AgentStatusCard name="Research Agent" status="active" />
          <AgentStatusCard name="Message Agent" status="active" />
        </div>
      </div>

      {/* Recent Activity */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
        <div className="space-y-4">
          {recentActivity.map(activity => (
            <div key={activity.id} className="flex items-start space-x-3 p-3 hover:bg-gray-50 rounded-lg transition">
              <div className="flex-shrink-0">
                <ActivityIcon type={activity.type} />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-900">{activity.message}</p>
                <p className="text-xs text-gray-500">
                  {activity.agent} • {activity.time}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <QuickActionButton
            label="Sync CRM Contacts"
            icon="🔄"
            description="Pull latest contacts from all CRMs"
          />
          <QuickActionButton
            label="Scan Inbox"
            icon="📥"
            description="Analyze recent emails for opportunities"
          />
          <QuickActionButton
            label="Generate Messages"
            icon="✍️"
            description="Create personalized outreach emails"
          />
        </div>
      </div>
    </div>
  )
}

function StatCard({ title, value, icon, color }) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    purple: 'bg-purple-50 text-purple-600',
    orange: 'bg-orange-50 text-orange-600',
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-gray-600">{title}</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">{value}</p>
        </div>
        <div className={`text-4xl ${colorClasses[color]} p-3 rounded-lg`}>
          {icon}
        </div>
      </div>
    </div>
  )
}

function AgentStatusCard({ name, status }) {
  return (
    <div className="border border-gray-200 rounded-lg p-4">
      <div className="flex items-center space-x-2">
        <div className={`w-3 h-3 rounded-full ${status === 'active' ? 'bg-green-500' : 'bg-gray-300'} animate-pulse`}></div>
        <span className="text-sm font-medium text-gray-900">{name}</span>
      </div>
      <p className="text-xs text-gray-500 mt-1 capitalize">{status}</p>
    </div>
  )
}

function ActivityIcon({ type }) {
  const icons = {
    crm: '👥',
    email: '📧',
    research: '🔍',
    message: '✍️'
  }

  return (
    <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center text-xl">
      {icons[type] || '•'}
    </div>
  )
}

function QuickActionButton({ label, icon, description }) {
  return (
    <button className="text-left p-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition">
      <div className="text-3xl mb-2">{icon}</div>
      <p className="font-medium text-gray-900">{label}</p>
      <p className="text-sm text-gray-500 mt-1">{description}</p>
    </button>
  )
}
