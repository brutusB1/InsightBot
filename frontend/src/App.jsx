import React, { useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import Dashboard from './components/Dashboard'
import CRMView from './components/CRMView'
import InboxView from './components/InboxView'
import MessageComposer from './components/MessageComposer'
import AgentOrchestrator from './components/AgentOrchestrator'

function App() {
  const [activeTab, setActiveTab] = useState('dashboard')

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-xl">IB</span>
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">InsightBot</h1>
                <p className="text-sm text-gray-500">Multi-Agent CRM & Inbox Intelligence</p>
              </div>
            </div>

            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-sm text-gray-600">5 Agents Active</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            <NavTab
              active={activeTab === 'dashboard'}
              onClick={() => setActiveTab('dashboard')}
              label="Dashboard"
            />
            <NavTab
              active={activeTab === 'orchestrator'}
              onClick={() => setActiveTab('orchestrator')}
              label="Agent Orchestrator"
            />
            <NavTab
              active={activeTab === 'crm'}
              onClick={() => setActiveTab('crm')}
              label="CRM Contacts"
            />
            <NavTab
              active={activeTab === 'inbox'}
              onClick={() => setActiveTab('inbox')}
              label="Intelligent Inbox"
            />
            <NavTab
              active={activeTab === 'composer'}
              onClick={() => setActiveTab('composer')}
              label="Message Composer"
            />
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'dashboard' && <Dashboard />}
        {activeTab === 'orchestrator' && <AgentOrchestrator />}
        {activeTab === 'crm' && <CRMView />}
        {activeTab === 'inbox' && <InboxView />}
        {activeTab === 'composer' && <MessageComposer />}
      </main>
    </div>
  )
}

function NavTab({ active, onClick, label }) {
  return (
    <button
      onClick={onClick}
      className={`px-3 py-4 text-sm font-medium border-b-2 transition-colors ${
        active
          ? 'border-blue-500 text-blue-600'
          : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
      }`}
    >
      {label}
    </button>
  )
}

export default App
