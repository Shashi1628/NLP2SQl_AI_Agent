import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { formatNumber } from '@/lib/utils'
import type { Dataset } from '@/lib/api'

interface DatasetSelectorProps {
  datasets: Dataset[]
  selectedDataset: string
  onDatasetChange: (dataset: string) => void
}

export default function DatasetSelector({ 
  datasets, 
  selectedDataset, 
  onDatasetChange 
}: DatasetSelectorProps) {
  if (datasets.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        <p>No datasets available. Upload a CSV file to get started.</p>
      </div>
    )
  }

  return (
    <div className="space-y-2">
      {datasets.map((dataset) => (
        <Card
          key={dataset.name}
          className={`cursor-pointer transition-colors ${
            selectedDataset === dataset.name
              ? 'ring-2 ring-blue-500 bg-blue-50'
              : 'hover:bg-gray-50'
          }`}
          onClick={() => onDatasetChange(dataset.name)}
        >
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-medium text-gray-900">{dataset.name}</h3>
                <p className="text-sm text-gray-500">
                  {formatNumber(dataset.row_count)} rows
                </p>
              </div>
              <div className="flex flex-col items-end space-y-1">
                <Badge variant="secondary">
                  {dataset.columns.length} columns
                </Badge>
                <p className="text-xs text-gray-400">
                  {new Date(dataset.last_modified).toLocaleDateString()}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}


