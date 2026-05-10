import { useQuery } from '@tanstack/react-query'
import apiClient from '../api/client'
import { Lock, Code2 } from 'lucide-react'

export function Templates() {
  const templatesQuery = useQuery({
    queryKey: ['templates'],
    queryFn: () => apiClient.get('/templates').then(r => r.data),
  })

  const vendorColors: Record<string, string> = {
    cisco_ios: 'bg-blue-100 text-blue-800',
    fortinet_fortios: 'bg-red-100 text-red-800',
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Configuration Templates</h1>
        <p className="text-gray-600">Pre-built templates for one-touch provisioning</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {templatesQuery.isLoading ? (
          <p className="col-span-full text-gray-600">Loading templates...</p>
        ) : templatesQuery.data?.length === 0 ? (
          <p className="col-span-full text-gray-600">No templates available.</p>
        ) : (
          templatesQuery.data?.map((template: any) => (
            <div key={template.id} className="bg-white border rounded-lg p-6 hover:shadow-lg transition">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="font-bold text-lg text-gray-900">{template.name}</h3>
                  <p className={`text-xs font-medium px-2 py-1 rounded mt-2 inline-block ${vendorColors[template.vendor] || 'bg-gray-100'}`}>
                    {template.vendor.replace('_', ' ')}
                  </p>
                </div>
                {template.is_builtin && (
                  <Lock size={20} className="text-gray-400" />
                )}
              </div>

              <p className="text-sm text-gray-600 mb-4">{template.description || 'No description'}</p>

              <div className="space-y-2 mb-4">
                <p className="text-xs text-gray-500 font-semibold">Template Slug:</p>
                <p className="text-sm font-mono bg-gray-50 p-2 rounded text-gray-900">{template.slug}</p>
              </div>

              <div className="space-y-2">
                <p className="text-xs text-gray-500 font-semibold">Parameters:</p>
                {template.parameters_schema?.required && (
                  <ul className="text-sm text-gray-600 space-y-1">
                    {template.parameters_schema.required.map((param: string) => (
                      <li key={param} className="flex items-center gap-2">
                        <Code2 size={14} />
                        {param}
                      </li>
                    ))}
                  </ul>
                )}
              </div>

              {template.is_builtin && (
                <div className="mt-4 bg-blue-50 border border-blue-200 rounded p-2">
                  <p className="text-xs text-blue-700">Built-in template (read-only)</p>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  )
}
