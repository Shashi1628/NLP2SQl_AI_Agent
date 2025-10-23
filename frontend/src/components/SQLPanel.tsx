import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Copy, ChevronDown, ChevronRight, Database } from 'lucide-react'
import { useToast } from '@/hooks/use-toast'

interface SQLPanelProps {
  sql: string
}

export default function SQLPanel({ sql }: SQLPanelProps) {
  const [isExpanded, setIsExpanded] = useState(false)
  const { toast } = useToast()

  const copyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(sql)
      toast({
        title: "Copied",
        description: "SQL query copied to clipboard",
      })
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to copy SQL query",
        variant: "destructive",
      })
    }
  }

  const formatSQL = (sql: string) => {
    // Basic SQL formatting
    return sql
      .replace(/\bSELECT\b/gi, '\nSELECT')
      .replace(/\bFROM\b/gi, '\nFROM')
      .replace(/\bWHERE\b/gi, '\nWHERE')
      .replace(/\bGROUP BY\b/gi, '\nGROUP BY')
      .replace(/\bORDER BY\b/gi, '\nORDER BY')
      .replace(/\bLIMIT\b/gi, '\nLIMIT')
      .replace(/\bJOIN\b/gi, '\nJOIN')
      .replace(/\bON\b/gi, '\n  ON')
      .trim()
  }

  if (!sql) {
    return null
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Database className="h-5 w-5 text-blue-600" />
            <CardTitle>Generated SQL</CardTitle>
          </div>
          <div className="flex items-center space-x-2">
            <Badge variant="outline">DuckDB</Badge>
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
            <Button variant="ghost" size="sm" onClick={copyToClipboard}>
              <Copy className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </CardHeader>
      {isExpanded && (
        <CardContent>
          <div className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto">
            <pre className="text-sm font-mono whitespace-pre-wrap">
              {formatSQL(sql)}
            </pre>
          </div>
        </CardContent>
      )}
    </Card>
  )
}


