import { BookOpen, ExternalLink } from 'lucide-react';

interface Reference {
  id: string;
  title: string;
  source: string;
  url?: string;
  fileName?: string;
  description: string;
}

const sampleReferences: Reference[] = [
  {
    id: '1',
    title: 'AEZ Land Assessments and Applications in Global:Regional:National Analyses',
    source: 'PDF',
    fileName: 'AEZ Land Assessments and Applications in Global:Regional:National Analyses.pdf',
    description: 'Agro-ecological zoning methods for land suitability at multiple scales.',
  },
  {
    id: '2',
    title: 'Climate-Smart Agriculture Sourcebook',
    source: 'FAO PDF',
    fileName: 'Climate-Smart Agriculture Sourcebook (FAO, PDF).pdf',
    description: 'FAO guidance on resilient, low-emission farming practices.',
  },
  {
    id: '3',
    title: 'Crop Production Manual',
    source: 'FAO PDF',
    fileName: 'Crop Production Manual (FAO PDF).pdf',
    description: 'Practical crop production techniques and agronomic recommendations.',
  },
  {
    id: '4',
    title: 'Global Agro-ecological Zones',
    source: 'PDF',
    fileName: 'Global Agro-ecological Zones.pdf',
    description: 'Global agro-ecological zone classifications and suitability analysis.',
  },
  {
    id: '5',
    title: 'ICAR Kharif Agro-Advisory for Farmers 2025',
    source: 'PDF',
    fileName: 'ICAR Kharif Agro-Advisory for Farmers 2025 (PDF).pdf',
    description: 'Seasonal advisories for Kharif cropping and farm operations.',
  },
  {
    id: '6',
    title: 'Integrated pest management of major pests and diseases in eastern Europe and the Caucasus',
    source: 'PDF',
    fileName: 'Integrated pest management of major pests and diseases in eastern Europe and the Caucasus.pdf',
    description: 'IPM strategies for key pests and diseases in the region.',
  },
  {
    id: '7',
    title: 'VITO-WorldCereal-rapport-FINAL_0',
    source: 'PDF',
    fileName: 'VITO-WorldCereal-rapport-FINAL_0.pdf',
    description: 'WorldCereal methods and results for global crop mapping.',
  },
  {
    id: '8',
    title: 'World Reference Base for Soil Resources',
    source: 'PDF',
    fileName: 'World Reference Base for Soil Resources.pdf',
    description: 'International soil classification and diagnostics framework.',
  },
];

function References() {
  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <div className="flex items-center gap-2 mb-6">
        <BookOpen className="w-6 h-6 text-green-600" />
        <h2 className="text-2xl font-bold text-gray-800">Knowledge Base References</h2>
      </div>

      <p className="text-gray-600 mb-6">
        Our AI-powered responses are based on verified agricultural resources and expert knowledge
        from trusted sources.
      </p>

      <div className="space-y-4">
        {sampleReferences.map((ref) => {
          const fileUrl = ref.url || (ref.fileName ? `/${encodeURI(ref.fileName)}` : '');

          return (
          <div
            key={ref.id}
            className="border border-green-200 rounded-lg p-4 hover:border-green-400 transition-colors"
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-gray-800 mb-1">{ref.title}</h3>
                <p className="text-sm text-green-600 mb-2">{ref.source}</p>
                <p className="text-gray-600 text-sm">{ref.description}</p>
              </div>
              {fileUrl && (
                <a
                  href={fileUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="ml-4 text-green-600 hover:text-green-700"
                >
                  <ExternalLink className="w-5 h-5" />
                </a>
              )}
            </div>
          </div>
          );
        })}
      </div>

      <div className="mt-8 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
        <p className="text-sm text-gray-700">
          <span className="font-semibold">Note:</span> All information provided is sourced from
          verified agricultural databases, government resources, and peer-reviewed research to
          ensure accurate and reliable farming guidance.
        </p>
      </div>
    </div>
  );
}

export default References;
