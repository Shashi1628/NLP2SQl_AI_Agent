import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Upload, Database, Settings, BookOpen, Send } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { useToast } from '@/hooks/use-toast'
import { apiClient, type Dataset, type QueryResponse } from '@/lib/api'
import DatasetSelector from '@/components/DatasetSelector'
import AnswerPanel from '@/components/AnswerPanel'
import SQLPanel from '@/components/SQLPanel'
import ChartPanel from '@/components/ChartPanel'
import SourcesPanel from '@/components/SourcesPanel'

export default function Home() {
  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [selectedDataset, setSelectedDataset] = useState<string>('')
  const [question, setQuestion] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [queryResponse, setQueryResponse] = useState<QueryResponse | null>(null)
  const { toast } = useToast()

  useEffect(() => {
    loadDatasets()
  }, [])

  const loadDatasets = async () => {
    try {
      const data = await apiClient.listDatasets()
      setDatasets(data)
      if (data.length > 0 && !selectedDataset) {
        setSelectedDataset(data[0].name)
      }
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to load datasets",
        variant: "destructive",
      })
    }
  }

  const handleFileUpload = async (file: File) => {
    try {
      setIsLoading(true)
      await apiClient.ingestCSV(file)
      await loadDatasets()
      toast({
        title: "Success",
        description: "CSV file uploaded and processed successfully",
      })
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to upload CSV file",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleAskQuestion = async () => {
    if (!question.trim() || !selectedDataset) {
      toast({
        title: "Error",
        description: "Please select a dataset and enter a question",
        variant: "destructive",
      })
      return
    }

    try {
      setIsLoading(true)
      const response = await apiClient.askQuestion({
        dataset: selectedDataset,
        question: question.trim(),
        role_mode: 'analyst',
        max_rows: 5000,
        settings: {
          currency: 'USD',
          timezone: 'America/New_York',
          pii_masking: 'none'
        }
      })
      setQueryResponse(response)
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to process question",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
      handleAskQuestion()
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <Database className="h-8 w-8 text-blue-600" />
                <h1 className="text-2xl font-bold text-gray-900">Financial AI Agent</h1>
              </div>
            </div>
            <nav className="flex items-center space-x-4">
              <Link to="/playbooks">
                <Button variant="ghost" size="sm">
                  <BookOpen className="h-4 w-4 mr-2" />
                  Playbooks
                </Button>
              </Link>
              <Link to="/settings">
                <Button variant="ghost" size="sm">
                  <Settings className="h-4 w-4 mr-2" />
                  Settings
                </Button>
              </Link>
            </nav>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Panel - Upload and Dataset Selection */}
          <div className="lg:col-span-1 space-y-6">
            {/* File Upload */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Upload className="h-5 w-5 mr-2" />
                  Upload CSV
                </CardTitle>
                <CardDescription>
                  Upload financial transaction data for analysis
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
                    <Upload className="h-12 w-12 mx-auto text-gray-400 mb-4" />
                    <p className="text-sm text-gray-600 mb-4">
                      Drag and drop your CSV file here, or click to browse
                    </p>
                    <input
                      type="file"
                      accept=".csv"
                      onChange={(e) => {
                        const file = e.target.files?.[0]
                        if (file) handleFileUpload(file)
                      }}
                      className="hidden"
                      id="file-upload"
                    />
                    <Button asChild>
                      <label htmlFor="file-upload" className="cursor-pointer">
                        Choose File
                      </label>
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Dataset Selection */}
            <Card>
              <CardHeader>
                <CardTitle>Select Dataset</CardTitle>
                <CardDescription>
                  Choose which dataset to analyze
                </CardDescription>
              </CardHeader>
              <CardContent>
                <DatasetSelector
                  datasets={datasets}
                  selectedDataset={selectedDataset}
                  onDatasetChange={setSelectedDataset}
                />
              </CardContent>
            </Card>
          </div>

          {/* Right Panel - Chat and Results */}
          <div className="lg:col-span-2 space-y-6">
            {/* Chat Interface */}
            <Card>
              <CardHeader>
                <CardTitle>Ask Questions</CardTitle>
                <CardDescription>
                  Ask natural language questions about your financial data
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <Textarea
                    placeholder="e.g., What is the total spend per merchant in Q2 2024? Show top 10 and include a bar chart."
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    onKeyDown={handleKeyPress}
                    className="min-h-[100px]"
                  />
                  <div className="flex justify-between items-center">
                    <p className="text-sm text-gray-500">
                      Press Ctrl+Enter to send
                    </p>
                    <Button 
                      onClick={handleAskQuestion}
                      disabled={isLoading || !question.trim() || !selectedDataset}
                    >
                      {isLoading ? (
                        <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2" />
                      ) : (
                        <Send className="h-4 w-4 mr-2" />
                      )}
                      Ask Question
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Results */}
            {queryResponse && (
              <div className="space-y-6">
                <AnswerPanel response={queryResponse} />
                <SQLPanel sql={queryResponse.sql} />
                {queryResponse.assets.chart_png && (
                  <ChartPanel chartData={queryResponse.assets.chart_png} />
                )}
                <SourcesPanel 
                  explain={queryResponse.explain}
                  preview={queryResponse.preview}
                  rowCount={queryResponse.row_count}
                />
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}


