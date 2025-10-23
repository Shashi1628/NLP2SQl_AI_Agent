import { useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Badge } from '@/components/ui/badge'
import { BookOpen, Plus, Play, Edit, Trash2, ArrowLeft } from 'lucide-react'
import { Link } from 'react-router-dom'

interface Playbook {
  id: string
  name: string
  description: string
  query: string
  category: string
  created_at: string
}

export default function Playbooks() {
  const [playbooks] = useState<Playbook[]>([
    {
      id: '1',
      name: 'Monthly P&L Analysis',
      description: 'Generate monthly profit and loss statement with variance analysis',
      query: 'Show monthly P&L with variance vs previous month and YoY where available. Include revenue, expenses, and net income.',
      category: 'Financial Reporting',
      created_at: '2024-01-15'
    },
    {
      id: '2',
      name: 'Top Merchants Q2',
      description: 'Identify top spending merchants for Q2 2024',
      query: 'What are the top 10 merchants by total spend in Q2 2024? Show amounts and include a bar chart.',
      category: 'Spending Analysis',
      created_at: '2024-01-10'
    },
    {
      id: '3',
      name: 'Cash Flow Analysis',
      description: 'Analyze cash-in vs cash-out patterns',
      query: 'Show cash-in vs cash-out by channel for the last 90 days. Highlight any spikes (>2σ from mean).',
      category: 'Cash Flow',
      created_at: '2024-01-08'
    },
    {
      id: '4',
      name: 'Recurring Subscriptions',
      description: 'Identify recurring subscription payments',
      query: 'Find recurring subscriptions over $20/month. Include merchant name and average monthly cost.',
      category: 'Subscription Analysis',
      created_at: '2024-01-05'
    }
  ])

  const [isCreating, setIsCreating] = useState(false)
  const [newPlaybook, setNewPlaybook] = useState({
    name: '',
    description: '',
    query: '',
    category: ''
  })

  const handleCreatePlaybook = () => {
    // In a real app, this would save to backend
    console.log('Creating playbook:', newPlaybook)
    setIsCreating(false)
    setNewPlaybook({ name: '', description: '', query: '', category: '' })
  }

  const getCategoryColor = (category: string) => {
    const colors: Record<string, string> = {
      'Financial Reporting': 'bg-blue-100 text-blue-800',
      'Spending Analysis': 'bg-green-100 text-green-800',
      'Cash Flow': 'bg-purple-100 text-purple-800',
      'Subscription Analysis': 'bg-orange-100 text-orange-800'
    }
    return colors[category] || 'bg-gray-100 text-gray-800'
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-4">
              <Link to="/">
                <Button variant="ghost" size="sm">
                  <ArrowLeft className="h-4 w-4 mr-2" />
                  Back to Home
                </Button>
              </Link>
              <div className="flex items-center space-x-2">
                <BookOpen className="h-8 w-8 text-blue-600" />
                <h1 className="text-2xl font-bold text-gray-900">Financial Playbooks</h1>
              </div>
            </div>
            <Button onClick={() => setIsCreating(true)}>
              <Plus className="h-4 w-4 mr-2" />
              New Playbook
            </Button>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {isCreating ? (
          <Card className="mb-6">
            <CardHeader>
              <CardTitle>Create New Playbook</CardTitle>
              <CardDescription>
                Create a reusable query template for common financial analyses
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Name
                  </label>
                  <Input
                    value={newPlaybook.name}
                    onChange={(e) => setNewPlaybook({ ...newPlaybook, name: e.target.value })}
                    placeholder="e.g., Monthly P&L Analysis"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Category
                  </label>
                  <Input
                    value={newPlaybook.category}
                    onChange={(e) => setNewPlaybook({ ...newPlaybook, category: e.target.value })}
                    placeholder="e.g., Financial Reporting"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Description
                </label>
                <Input
                  value={newPlaybook.description}
                  onChange={(e) => setNewPlaybook({ ...newPlaybook, description: e.target.value })}
                  placeholder="Brief description of what this playbook does"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Query Template
                </label>
                <Textarea
                  value={newPlaybook.query}
                  onChange={(e) => setNewPlaybook({ ...newPlaybook, query: e.target.value })}
                  placeholder="Enter the natural language query template..."
                  className="min-h-[100px]"
                />
              </div>
              <div className="flex justify-end space-x-2">
                <Button variant="outline" onClick={() => setIsCreating(false)}>
                  Cancel
                </Button>
                <Button onClick={handleCreatePlaybook}>
                  Create Playbook
                </Button>
              </div>
            </CardContent>
          </Card>
        ) : null}

        {/* Playbooks Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {playbooks.map((playbook) => (
            <Card key={playbook.id} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <CardTitle className="text-lg">{playbook.name}</CardTitle>
                    <CardDescription className="mt-1">
                      {playbook.description}
                    </CardDescription>
                  </div>
                  <div className="flex space-x-1">
                    <Button variant="ghost" size="sm">
                      <Edit className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="sm">
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
                <div className="flex items-center space-x-2 mt-2">
                  <Badge className={getCategoryColor(playbook.category)}>
                    {playbook.category}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className="bg-gray-50 p-3 rounded-md">
                    <p className="text-sm text-gray-700 italic">
                      "{playbook.query}"
                    </p>
                  </div>
                  <div className="flex items-center justify-between">
                    <p className="text-xs text-gray-500">
                      Created {new Date(playbook.created_at).toLocaleDateString()}
                    </p>
                    <Button size="sm" className="ml-auto">
                      <Play className="h-4 w-4 mr-1" />
                      Run
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {playbooks.length === 0 && (
          <div className="text-center py-12">
            <BookOpen className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No playbooks yet</h3>
            <p className="text-gray-500 mb-4">
              Create your first playbook to save common financial queries
            </p>
            <Button onClick={() => setIsCreating(true)}>
              <Plus className="h-4 w-4 mr-2" />
              Create Playbook
            </Button>
          </div>
        )}
      </div>
    </div>
  )
}


