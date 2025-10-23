import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { ChevronDown, ChevronRight, Table, Download, Eye } from 'lucide-react'
import { formatNumber } from '@/lib/utils'

interface SourcesPanelProps {
  explain: {
    tables: string[]
    columns: string[]
  }
  preview: Record<string, any>[]
  rowCount: number
}

export default function SourcesPanel({ explain, preview, rowCount }: SourcesPanelProps) {
  const [isExpanded, setIsExpanded] = useState(false)

  const downloadCSV = () => {
    if (preview.length === 0) return

    const headers = Object.keys(preview[0])
    const csvContent = [
      headers.join(','),
      ...preview.map(row => 
        headers.map(header => {
          const value = row[header]
          // Escape values that contain commas or quotes
          if (typeof value === 'string' && (value.includes(',') || value.includes('"'))) {
            return `"${value.replace(/"/g, '""')}"`
          }
          return value
        }).join(',')
      )
    ].join('\n')

    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `financial-data-${new Date().toISOString().split('T')[0]}.csv`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Table className="h-5 w-5 text-purple-600" />
            <CardTitle>Data Sources & Preview</CardTitle>
          </div>
          <div className="flex items-center space-x-2">
            <Badge variant="outline">
              {formatNumber(rowCount)} total rows
            </Badge>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setIsExpanded(!isExpanded)}
            >
              {isExpanded ? (
                <ChevronDown className="h-4 w-4" />
              ) : (
                <ChevronRight className="h-4 w-4" />
              )}
            </Button>
          </div>
        </div>
      </CardHeader>
      {isExpanded && (
        <CardContent>
          <div className="space-y-4">
            {/* Data Sources */}
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Data Sources</h4>
              <div className="flex flex-wrap gap-2">
                {explain.tables.map((table, index) => (
                  <Badge key={index} variant="secondary">
                    {table}
                  </Badge>
                ))}
              </div>
              <div className="mt-2">
                <h5 className="text-sm font-medium text-gray-700 mb-1">Columns Used:</h5>
                <div className="flex flex-wrap gap-1">
                  {explain.columns.map((column, index) => (
                    <Badge key={index} variant="outline" className="text-xs">
                      {column}
                    </Badge>
                  ))}
                </div>
              </div>
            </div>

            {/* Data Preview */}
            {preview.length > 0 && (
              <div>
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-medium text-gray-900">Data Preview</h4>
                  <Button variant="outline" size="sm" onClick={downloadCSV}>
                    <Download className="h-4 w-4 mr-1" />
                    Download CSV
                  </Button>
                </div>
                <div className="overflow-x-auto border rounded-lg">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        {Object.keys(preview[0]).map((header) => (
                          <th
                            key={header}
                            className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
                          >
                            {header}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {preview.slice(0, 10).map((row, index) => (
                        <tr key={index} className="hover:bg-gray-50">
                          {Object.values(row).map((value, cellIndex) => (
                            <td
                              key={cellIndex}
                              className="px-4 py-2 text-sm text-gray-900"
                            >
                              {typeof value === 'number' 
                                ? formatNumber(value)
                                : String(value)
                              }
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {preview.length > 10 && (
                    <div className="px-4 py-2 text-sm text-gray-500 bg-gray-50">
                      Showing first 10 rows of {formatNumber(rowCount)} total rows
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        </CardContent>
      )}
    </Card>
  )
}


