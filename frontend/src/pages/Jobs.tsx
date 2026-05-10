import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import apiClient from '../api/client'
import { ChevronRight, Clock } from 'lucide-react'

export function Jobs() {
  const jobsQuery = useQuery({
    queryKey: ['jobs'],
    queryFn: () => apiClient.get('/jobs').then(r => r.data),
    refetchInterval: 5000,
  })

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'success':
        return 'bg-green-100 text-green-800'
      case 'failed':
        return 'bg-red-100 text-red-800'
      case 'running':
      case 'assigned':
        return 'bg-blue-100 text-blue-800'
      default:
        return 'bg-yellow-100 text-yellow-800'
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Jobs</h1>
        <p className="text-gray-600">Configuration deployment jobs and execution status</p>
      </div>

      <div className="bg-white rounded-lg border overflow-hidden">
        {jobsQuery.isLoading ? (
          <p className="p-6 text-gray-600">Loading jobs...</p>
        ) : jobsQuery.data?.length === 0 ? (
          <p className="p-6 text-gray-600">No jobs yet. Apply a template to a device to create one.</p>
        ) : (
          <table className="w-full">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Device</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Template</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Status</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Created</th>
                <th className="px-6 py-3 text-right text-sm font-semibold text-gray-900">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {jobsQuery.data?.map((job: any) => (
                <tr key={job.id} className="hover:bg-gray-50">
                  <td className="px-6 py-3 text-sm text-gray-900 font-medium">{job.device_id}</td>
                  <td className="px-6 py-3 text-sm text-gray-900">{job.template_id || '-'}</td>
                  <td className="px-6 py-3 text-sm">
                    <span className={`px-3 py-1 rounded text-xs font-medium ${getStatusColor(job.status)}`}>
                      {job.status}
                    </span>
                  </td>
                  <td className="px-6 py-3 text-sm text-gray-600 flex items-center gap-2">
                    <Clock size={14} />
                    {new Date(job.created_at).toLocaleString()}
                  </td>
                  <td className="px-6 py-3 text-right">
                    <Link
                      to={`/jobs/${job.id}`}
                      className="text-blue-600 hover:text-blue-700 flex items-center gap-1 justify-end"
                    >
                      View <ChevronRight size={16} />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
