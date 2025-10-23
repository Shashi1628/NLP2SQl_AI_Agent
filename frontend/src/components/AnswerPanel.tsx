import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { CheckCircle, XCircle, Clock, TrendingUp } from 'lucide-react'
import type { QueryResponse } from '@/lib/api'

interface AnswerPanelProps {
  response: QueryResponse
}

export default function AnswerPanel({ response }: AnswerPanelProps) {
  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'bg-green-100 text-green-800'
    if (confidence >= 0.6) return 'bg-yellow-100 text-yellow-800'
    return 'bg-red-100 text-red-800'
  }

  const getConfidenceIcon = (confidence: number) => {
    if (confidence >= 0.8) return <CheckCircle className="h-4 w-4" />
    if (confidence >= 0.6) return <Clock className="h-4 w-4" />
    return <XCircle className="h-4 w-4" />
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>Analysis Results</CardTitle>
          <div className="flex items-center space-x-4">
            <Badge className={getConfidenceColor(response.confidence)}>
              {getConfidenceIcon(response.confidence)}
              <span className="ml-1">
                {Math.round(response.confidence * 100)}% confidence
              </span>
            </Badge>
            <Badge variant="outline">
              <Clock className="h-3 w-3 mr-1" />
              {response.timing_ms}ms
            </Badge>
            <Badge variant="outline">
              <TrendingUp className="h-3 w-3 mr-1" />
              {response.row_count} rows
            </Badge>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {/* Answer Text */}
          <div className="prose max-w-none">
            <p className="text-gray-700 leading-relaxed">
              {response.answer_text}
            </p>
          </div>

          {/* Validation Results */}
          {response.validations.length > 0 && (
            <div className="border-t pt-4">
              <h4 className="font-medium text-gray-900 mb-3">Data Quality Checks</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {response.validations.map((validation, index) => (
                  <div
                    key={index}
                    className={`flex items-center space-x-2 p-2 rounded-md ${
                      validation.pass ? 'bg-green-50' : 'bg-red-50'
                    }`}
                  >
                    {validation.pass ? (
                      <CheckCircle className="h-4 w-4 text-green-600" />
                    ) : (
                      <XCircle className="h-4 w-4 text-red-600" />
                    )}
                    <div className="flex-1">
                      <p className="text-sm font-medium text-gray-900">
                        {validation.name.replace(/_/g, ' ')}
                      </p>
                      <p className="text-xs text-gray-600">
                        {validation.detail}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  )
}


