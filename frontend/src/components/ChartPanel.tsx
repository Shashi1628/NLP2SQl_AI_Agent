import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Download, BarChart3 } from 'lucide-react'

interface ChartPanelProps {
  chartData: string // base64 encoded PNG
}

export default function ChartPanel({ chartData }: ChartPanelProps) {
  const downloadChart = () => {
    const link = document.createElement('a')
    link.href = `data:image/png;base64,${chartData}`
    link.download = `financial-chart-${new Date().toISOString().split('T')[0]}.png`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <BarChart3 className="h-5 w-5 text-green-600" />
            <CardTitle>Chart Visualization</CardTitle>
          </div>
          <button
            onClick={downloadChart}
            className="flex items-center space-x-1 text-sm text-blue-600 hover:text-blue-800"
          >
            <Download className="h-4 w-4" />
            <span>Download</span>
          </button>
        </div>
      </CardHeader>
      <CardContent>
        <div className="flex justify-center">
          <img
            src={`data:image/png;base64,${chartData}`}
            alt="Financial Chart"
            className="max-w-full h-auto rounded-lg shadow-sm border"
          />
        </div>
      </CardContent>
    </Card>
  )
}


