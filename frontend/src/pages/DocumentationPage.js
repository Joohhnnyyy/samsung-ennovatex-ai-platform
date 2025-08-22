import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import ApiCodeBlock from '../components/ApiCodeBlock';

// Define code examples as constants to avoid JSX syntax issues
const metricsExample = `# Get performance metrics
GET /api/v1/metrics

# Response
{
  "latency_ms": 120,
  "battery_usage": "5%",
  "throughput": "32 requests/sec"
}`;

const healthCheckExample = `# Prometheus metrics endpoint
GET /metrics

# Health check endpoint
GET /health

# Response
{
  "status": "healthy",
  "version": "1.2.3",
  "uptime": 86400,
  "components": {
    "api": "healthy",
    "database": "healthy",
    "cache": "healthy",
    "models": {
      "text": "healthy",
      "image": "healthy",
      "audio": "healthy",
      "video": "healthy"
    }
  }
}`;

const adapterConfigExample = `{
  "adapters": {
    "text": {
      "type": "TextAdapter",
      "config": {
        "default_model": "samsung-text-001",
        "cache_dir": "/path/to/model/cache",
        "max_batch_size": 16,
        "device": "cuda"
      }
    },
    "custom_text": {
      "type": "CustomTextAdapter",
      "config": {
        "model_name": "my-specialized-model",
        "custom_parameter": "value"
      }
    }
  }
}`;

// Separate component for Python code example
const PythonCodeExample = () => {
  return (
    <div className="bg-gray-800 text-white p-4 rounded-samsung overflow-x-auto mb-4">
      <pre className="whitespace-pre-wrap">
        <code>
{`import requests

# API endpoint
url = "http://localhost:8000/api/v1/text/generate"

# Authentication headers
headers = {
  "Authorization": "Bearer YOUR_ACCESS_TOKEN",
  "Content-Type": "application/json"
}

# Request payload
payload = {
  "text": "Samsung's vision for the future of AI is",
  "max_tokens": 100,
  "temperature": 0.7
}

# Send request
response = requests.post(url, json=payload, headers=headers)

# Print response
print(response.json())`}
        </code>
      </pre>
    </div>
  );
};

const DocumentationPage = () => {
  const [activeSection, setActiveSection] = useState('getting-started');
  
  // Documentation sections
  const sections = [
    { id: 'getting-started', title: 'Getting Started' },
    { id: 'api-reference', title: 'API Reference' },
    { id: 'models', title: 'Models' },
    { id: 'adapters', title: 'Adapters' },
    { id: 'performance', title: 'Performance' },
    { id: 'deployment', title: 'Deployment' },
    { id: 'faq', title: 'FAQ' },
  ];
  
  // Documentation content
  const content = {
    'getting-started': (
      <div>
        <h2 className="text-2xl font-bold mb-4">Getting Started with EnnovateX AI Platform</h2>
        
        <div className="mb-6">
          <h3 className="text-xl font-semibold mb-2">Overview</h3>
          <p className="mb-4">
            Samsung EnnovateX AI Platform is a comprehensive solution for integrating multimodal AI capabilities into your applications.
            The platform supports text, image, audio, and video processing through a unified API interface.
          </p>
          <p>
            This documentation will guide you through setting up, configuring, and using the platform effectively.
          </p>
        </div>
        
        <div className="mb-6">
          <h3 className="text-xl font-semibold mb-2">Installation</h3>
          <p className="mb-4">You can install the EnnovateX AI Platform using Docker:</p>
          
          <div className="bg-gray-800 text-white p-4 rounded-samsung overflow-x-auto mb-4">
            <pre className="whitespace-pre-wrap">
              <code>
{`# Clone the repository
git clone https://github.com/samsung/ennovatex-ai-platform.git

# Navigate to the project directory
cd ennovatex-ai-platform

# Start the services using Docker Compose
docker-compose up -d`}
              </code>
            </pre>
          </div>
          
          <p>
            This will start both the backend API server and the frontend interface.
            The API will be available at <code className="bg-gray-100 px-1 py-0.5 rounded">http://localhost:8000</code> and 
            the frontend at <code className="bg-gray-100 px-1 py-0.5 rounded">http://localhost:3000</code>.
          </p>
        </div>
        
        <div className="mb-6">
          <h3 className="text-xl font-semibold mb-2">Quick Start</h3>
          <p className="mb-4">Here's a simple example of using the EnnovateX API for text generation:</p>
          
          <PythonCodeExample />
          
          <p>
            Check out the <Link to="#" className="text-samsung-blue hover:underline" onClick={() => setActiveSection('api-reference')}>API Reference</Link> section for more detailed examples.
          </p>
        </div>
        
        <div>
          <h3 className="text-xl font-semibold mb-2">Next Steps</h3>
          <ul className="list-disc pl-5 space-y-2">
            <li>Explore the <Link to="#" className="text-samsung-blue hover:underline" onClick={() => setActiveSection('models')}>available models</Link> for each modality</li>
            <li>Learn about the <Link to="#" className="text-samsung-blue hover:underline" onClick={() => setActiveSection('adapters')}>adapter architecture</Link> for extending functionality</li>
            <li>Try out the <Link to="/demo" className="text-samsung-blue hover:underline">interactive demo</Link> to see the platform in action</li>
            <li>Review <Link to="#" className="text-samsung-blue hover:underline" onClick={() => setActiveSection('performance')}>performance considerations</Link> for production deployments</li>
          </ul>
        </div>
      </div>
    ),
    
    'api-reference': (
      <div>
        <h2 className="text-2xl font-bold mb-4">API Reference</h2>
        
        <div className="mb-6">
          <h3 className="text-xl font-semibold mb-2">Base URL</h3>
          <p className="mb-2">
            All API endpoints are relative to the base URL:
          </p>
          <div className="bg-gray-100 p-2 rounded-samsung">
            <code>http://localhost:8000/api/v1</code>
          </div>
        </div>
        
        <div className="mb-6">
          <h3 className="text-xl font-semibold mb-2">Authentication</h3>
          <p className="mb-4">
            The API uses JWT token-based authentication. To authenticate, send a POST request to <code className="bg-gray-100 px-1 py-0.5 rounded">/auth/token</code> with your credentials:
          </p>
          
          <ApiCodeBlock
            code={`POST /auth/token
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}`}
          />
          
          <p className="mb-2">The response will include an access token:</p>
          
          <ApiCodeBlock
            code={`{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}`}
          />
          
          <p>
            Include this token in the Authorization header for all subsequent requests:
            <br />
            <code className="bg-gray-100 px-1 py-0.5 rounded">Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...</code>
          </p>
        </div>
        
        <div className="mb-6">
          <h3 className="text-xl font-semibold mb-2">Text Endpoints</h3>
          
          <div className="border border-gray-200 rounded-samsung mb-4">
            <div className="bg-gray-50 p-4 border-b border-gray-200">
              <div className="flex items-center">
                <span className="bg-green-500 text-white px-2 py-1 rounded text-xs font-bold mr-2">POST</span>
                <code>/text/generate</code>
              </div>
              <p className="mt-1 text-sm text-gray-600">Generate text based on a prompt</p>
            </div>
            <div className="p-4">
              <h4 className="font-semibold mb-2">Request Body</h4>
              <div className="bg-gray-800 text-white p-3 rounded-samsung overflow-x-auto mb-4">
                <pre className="whitespace-pre-wrap text-sm">
                  <code>
{`{
  "text": "Samsung's vision for the future of AI is",
  "max_tokens": 100,
  "temperature": 0.7,
  "model": "samsung-text-001"
}`}
                  </code>
                </pre>
              </div>
              
              <h4 className="font-semibold mb-2">Response</h4>
              <div className="bg-gray-800 text-white p-3 rounded-samsung overflow-x-auto">
                <pre className="whitespace-pre-wrap text-sm">
                  <code>
{`{
  "generated_text": "Samsung's vision for the future of AI is centered around creating technology that enhances human capabilities while respecting privacy and security. We believe in developing AI systems that are accessible, ethical, and beneficial to society across various domains including healthcare, smart homes, and personal productivity.",
  "model_used": "samsung-text-001",
  "processing_time": 0.245
}`}
                  </code>
                </pre>
              </div>
            </div>
          </div>
          
          <div className="border border-gray-200 rounded-samsung">
            <div className="bg-gray-50 p-4 border-b border-gray-200">
              <div className="flex items-center">
                <span className="bg-green-500 text-white px-2 py-1 rounded text-xs font-bold mr-2">POST</span>
                <code>/text/classify</code>
              </div>
              <p className="mt-1 text-sm text-gray-600">Classify text into categories</p>
            </div>
            <div className="p-4">
              <h4 className="font-semibold mb-2">Request Body</h4>
              <div className="bg-gray-800 text-white p-3 rounded-samsung overflow-x-auto mb-4">
                <pre className="whitespace-pre-wrap text-sm">
                  <code>
{`{
  "text": "Samsung's new smartphone features an innovative AI assistant",
  "model": "samsung-text-classifier-001" /* Optional */
}`}
                  </code>
                </pre>
              </div>
              
              <h4 className="font-semibold mb-2">Response</h4>
              <ApiCodeBlock
                code={`{
  "categories": [
    { "label": "Technology", "confidence": 0.92 },
    { "label": "Mobile Devices", "confidence": 0.87 },
    { "label": "Artificial Intelligence", "confidence": 0.76 }
  ],
  "model_used": "samsung-text-classifier-001",
  "processing_time": 0.118
}`}
              />
            </div>
          </div>
        </div>
        
        <p className="text-center text-gray-600 mt-4">
          For complete API documentation, please refer to the
          <a href="#" className="text-samsung-blue hover:underline ml-1">full API specification</a>.
        </p>
      </div>
    ),
    
    'models': (
      <div>
        <h2 className="text-2xl font-bold mb-4">Available Models</h2>
        
        <p className="mb-6">
          The Samsung EnnovateX AI Platform provides access to a variety of foundation models across different modalities.
          Each model is optimized for specific tasks and use cases.
        </p>
        
        <div className="mb-8">
          <h3 className="text-xl font-semibold mb-4">Text Models</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-text-001</h4>
              <p className="text-sm text-gray-600 mb-2">General purpose text generation model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Size:</span> 7B parameters</li>
                <li><span className="font-medium">Context:</span> 4K tokens</li>
                <li><span className="font-medium">Best for:</span> Creative writing, summarization</li>
              </ul>
            </div>
            
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-text-002</h4>
              <p className="text-sm text-gray-600 mb-2">Advanced text generation model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Size:</span> 13B parameters</li>
                <li><span className="font-medium">Context:</span> 8K tokens</li>
                <li><span className="font-medium">Best for:</span> Complex reasoning, code generation</li>
              </ul>
            </div>
            
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-text-classifier-001</h4>
              <p className="text-sm text-gray-600 mb-2">Text classification model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Categories:</span> 100+</li>
                <li><span className="font-medium">Languages:</span> 20+ supported</li>
                <li><span className="font-medium">Best for:</span> Content categorization, sentiment analysis</li>
              </ul>
            </div>
            
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-text-embedding-001</h4>
              <p className="text-sm text-gray-600 mb-2">Text embedding model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Dimensions:</span> 768</li>
                <li><span className="font-medium">Best for:</span> Semantic search, clustering, similarity</li>
              </ul>
            </div>
          </div>
        </div>
        
        <div className="mb-8">
          <h3 className="text-xl font-semibold mb-4">Image Models</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-vision-001</h4>
              <p className="text-sm text-gray-600 mb-2">General purpose image understanding model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Resolution:</span> Up to 1024x1024</li>
                <li><span className="font-medium">Best for:</span> Image classification, object detection</li>
              </ul>
            </div>
            
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-segmentation-001</h4>
              <p className="text-sm text-gray-600 mb-2">Image segmentation model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Resolution:</span> Up to 2048x2048</li>
                <li><span className="font-medium">Segments:</span> 150+ object categories</li>
                <li><span className="font-medium">Best for:</span> Precise object boundaries, scene parsing</li>
              </ul>
            </div>
            
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-image-gen-001</h4>
              <p className="text-sm text-gray-600 mb-2">Image generation model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Resolution:</span> 512x512, 768x768, 1024x1024</li>
                <li><span className="font-medium">Best for:</span> Creative image generation from text prompts</li>
              </ul>
            </div>
          </div>
        </div>
        
        <div className="mb-8">
          <h3 className="text-xl font-semibold mb-4">Audio Models</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-speech-001</h4>
              <p className="text-sm text-gray-600 mb-2">Speech recognition model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Languages:</span> 30+ supported</li>
                <li><span className="font-medium">Best for:</span> Transcription, voice commands</li>
              </ul>
            </div>
            
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-audio-classifier-001</h4>
              <p className="text-sm text-gray-600 mb-2">Audio classification model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Categories:</span> 50+ sound types</li>
                <li><span className="font-medium">Best for:</span> Environmental sound recognition, music classification</li>
              </ul>
            </div>
          </div>
        </div>
        
        <div>
          <h3 className="text-xl font-semibold mb-4">Video Models</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-video-action-001</h4>
              <p className="text-sm text-gray-600 mb-2">Action recognition model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Actions:</span> 400+ recognized</li>
                <li><span className="font-medium">Best for:</span> Human activity recognition, gesture detection</li>
              </ul>
            </div>
            
            <div className="border border-gray-200 rounded-samsung p-4">
              <h4 className="font-bold text-lg mb-1">samsung-video-tracking-001</h4>
              <p className="text-sm text-gray-600 mb-2">Object tracking model</p>
              <ul className="text-sm space-y-1">
                <li><span className="font-medium">Resolution:</span> Up to 4K</li>
                <li><span className="font-medium">Best for:</span> Multi-object tracking, motion analysis</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    ),
    
    'adapters': (
      <div>
        <h2 className="text-2xl font-bold mb-4">Adapter Architecture</h2>
        
        <p className="mb-6">
          The Samsung EnnovateX AI Platform uses an adapter-based architecture to provide a flexible and extensible framework
          for integrating various AI models and capabilities.
        </p>
        
        <div className="mb-8">
          <h3 className="text-xl font-semibold mb-2">What are Adapters?</h3>
          <p className="mb-4">
            Adapters are modular components that provide a standardized interface between the platform's core API and the underlying
            AI models. Each adapter is responsible for handling a specific modality (text, image, audio, video) and translating
            between the API's request/response format and the model-specific inputs/outputs.
          </p>
          <p>
            This architecture allows for easy swapping of models, version updates, and custom implementations without changing
            the core API or client applications.
          </p>
        </div>
        
        <div className="mb-8">
          <h3 className="text-xl font-semibold mb-2">Adapter Types</h3>
          
          <div className="space-y-4">
            <div className="border-l-4 border-samsung-blue pl-4 py-2">
              <h4 className="font-bold">TextAdapter</h4>
              <p className="text-sm text-gray-600">
                Handles text generation, classification, embedding, and other text-based tasks.
                Supports various language models and can be extended for specialized NLP tasks.
              </p>
            </div>
            
            <div className="border-l-4 border-samsung-green pl-4 py-2">
              <h4 className="font-bold">ImageAdapter</h4>
              <p className="text-sm text-gray-600">
                Manages image classification, object detection, segmentation, and generation.
                Provides utilities for image preprocessing and result visualization.
              </p>
            </div>
            
            <div className="border-l-4 border-samsung-purple pl-4 py-2">
              <h4 className="font-bold">AudioAdapter</h4>
              <p className="text-sm text-gray-600">
                Handles speech recognition, audio classification, and sound processing.
                Includes tools for audio feature extraction and format conversion.
              </p>
            </div>
            
            <div className="border-l-4 border-samsung-orange pl-4 py-2">
              <h4 className="font-bold">VideoAdapter</h4>
              <p className="text-sm text-gray-600">
                Manages video analysis, action recognition, and object tracking.
                Supports frame extraction, temporal processing, and efficient streaming.
              </p>
            </div>
            
            <div className="border-l-4 border-samsung-red pl-4 py-2">
              <h4 className="font-bold">MultimodalAdapter</h4>
              <p className="text-sm text-gray-600">
                Combines inputs from multiple modalities for integrated analysis.
                Coordinates between specialized adapters and handles fusion of different data types.
              </p>
            </div>
          </div>
        </div>
        
        <div className="mb-8">
          <h3 className="text-xl font-semibold mb-2">Creating Custom Adapters</h3>
          <p className="mb-4">
            You can extend the platform by creating custom adapters for specialized models or tasks.
            Each adapter must implement the standard interface for its modality and can be registered with the platform at runtime.
          </p>
          
          <div className="bg-gray-800 text-white p-4 rounded-samsung overflow-x-auto mb-4">
            <pre className="whitespace-pre-wrap">
              <code>
{`from samsung_ai_project.backend.adapters.base import BaseAdapter

class CustomTextAdapter(BaseAdapter):
    """Custom adapter for specialized text processing"""
    
    def __init__(self, config):
        super().__init__(config)
        self.model_name = config.get("model_name", "custom-text-model")
        # Initialize your custom model here
        
    def generate(self, text, max_tokens=100, temperature=0.7):
        """Generate text based on the input prompt"""
        # Implement your custom generation logic
        result = self._process_text(text, max_tokens, temperature)
        return {"generated_text": result}
    
    def _process_text(self, text, max_tokens, temperature):
        # Your custom processing logic here
        pass

# Register the custom adapter
from samsung_ai_project.backend.adapters import register_adapter
register_adapter("custom_text", CustomTextAdapter)`}
              </code>
            </pre>
          </div>
        </div>
        
        <div>
          <h3 className="text-xl font-semibold mb-2">Adapter Configuration</h3>
          <p className="mb-4">
            Adapters can be configured through the platform's configuration system. Each adapter can have its own settings
            for model selection, performance optimization, and behavior customization.
          </p>
          
          <div className="bg-gray-800 text-white p-4 rounded-samsung overflow-x-auto">
            <pre className="whitespace-pre-wrap">
              <code>
                {adapterConfigExample}
              </code>
            </pre>
          </div>
        </div>
      ),
      
      'performance': (
        <div>
          <h2 className="text-2xl font-bold mb-4">Performance Considerations</h2>
          
          <p className="mb-6">
            The Samsung EnnovateX AI Platform is designed to provide high-performance AI capabilities while being efficient
            with computational resources. This section covers key performance considerations and optimization strategies.
          </p>
          
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-2">Hardware Requirements</h3>
            
            <div className="overflow-x-auto">
              <table className="min-w-full border border-gray-200 rounded-samsung">
                <thead>
                  <tr className="bg-gray-50">
                    <th className="py-2 px-4 border-b text-left">Deployment Scale</th>
                    <th className="py-2 px-4 border-b text-left">CPU</th>
                    <th className="py-2 px-4 border-b text-left">RAM</th>
                    <th className="py-2 px-4 border-b text-left">GPU</th>
                    <th className="py-2 px-4 border-b text-left">Storage</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="py-2 px-4 border-b">Development</td>
                    <td className="py-2 px-4 border-b">4+ cores</td>
                    <td className="py-2 px-4 border-b">16+ GB</td>
                    <td className="py-2 px-4 border-b">Optional</td>
                    <td className="py-2 px-4 border-b">50+ GB SSD</td>
                  </tr>
                  <tr>
                    <td className="py-2 px-4 border-b">Small Production</td>
                    <td className="py-2 px-4 border-b">8+ cores</td>
                    <td className="py-2 px-4 border-b">32+ GB</td>
                    <td className="py-2 px-4 border-b">1x NVIDIA T4 or better</td>
                    <td className="py-2 px-4 border-b">100+ GB SSD</td>
                  </tr>
                  <tr>
                    <td className="py-2 px-4 border-b">Medium Production</td>
                    <td className="py-2 px-4 border-b">16+ cores</td>
                    <td className="py-2 px-4 border-b">64+ GB</td>
                    <td className="py-2 px-4 border-b">2-4x NVIDIA A10 or better</td>
                    <td className="py-2 px-4 border-b">500+ GB SSD</td>
                  </tr>
                  <tr>
                    <td className="py-2 px-4 border-b">Large Production</td>
                    <td className="py-2 px-4 border-b">32+ cores</td>
                    <td className="py-2 px-4 border-b">128+ GB</td>
                    <td className="py-2 px-4 border-b">4-8x NVIDIA A100 or better</td>
                    <td className="py-2 px-4 border-b">1+ TB SSD</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
          
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-2">Optimization Strategies</h3>
            
            <div className="space-y-4">
              <div className="bg-blue-50 p-4 rounded-samsung">
                <h4 className="font-bold">Model Quantization</h4>
                <p className="text-sm">
                  The platform supports various quantization methods (INT8, FP16) to reduce model size and increase inference speed.
                  Configure quantization in the adapter settings based on your accuracy/performance requirements.
                </p>
              </div>
              
              <div className="bg-green-50 p-4 rounded-samsung">
                <h4 className="font-bold">Batch Processing</h4>
                <p className="text-sm">
                  For high-throughput scenarios, use batch processing to efficiently handle multiple requests.
                  Adjust the batch size in the configuration based on your hardware capabilities and latency requirements.
                </p>
              </div>
              
              <div className="bg-purple-50 p-4 rounded-samsung">
                <h4 className="font-bold">Caching</h4>
                <p className="text-sm">
                  The platform includes a caching system for frequently requested operations.
                  Configure cache size and expiration policies in the settings to optimize for your specific workload patterns.
                </p>
              </div>
              
              <div className="bg-yellow-50 p-4 rounded-samsung">
                <h4 className="font-bold">Model Selection</h4>
                <p className="text-sm">
                  Choose the appropriate model size for your use case. Smaller models offer faster inference with lower resource
                  requirements, while larger models provide higher accuracy for complex tasks.
                </p>
              </div>
            </div>
          </div>
          
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-2">Performance Monitoring</h3>
            <p className="mb-4">
              The platform includes built-in performance monitoring tools to help you track resource usage, latency, and throughput.
              Access these metrics through the dashboard or the metrics API endpoint.
            </p>
            
            <div className="bg-gray-800 text-white p-4 rounded-samsung overflow-x-auto">
              <pre className="whitespace-pre-wrap">
                <code>{metricsExample}
                </code>
              </pre>
            </div>
          </div>
          
          <div>
            <h3 className="text-xl font-semibold mb-2">Scaling Guidelines</h3>
            <p className="mb-4">
              For high-load production environments, consider these scaling approaches:
            </p>
            
            <ul className="list-disc pl-5 space-y-2">
              <li>
                <span className="font-medium">Horizontal Scaling:</span> Deploy multiple instances of the platform behind a load balancer.
                The stateless API design makes this straightforward.  
              </li>
              <li>
                <span className="font-medium">Vertical Scaling:</span> For memory-intensive models, increase RAM and GPU memory.
                This is particularly important for large language models and video processing.
              </li>
              <li>
                <span className="font-medium">Distributed Processing:</span> For very large workloads, enable the distributed processing
                mode in the configuration to spread computation across multiple nodes.
              </li>
              <li>
                <span className="font-medium">Model Partitioning:</span> For extremely large models, enable model partitioning to
                distribute model layers across multiple GPUs.
              </li>
            </ul>
          </div>
        </div>
      ),
      
      'deployment': (
        <div>
          <h2 className="text-2xl font-bold mb-4">Deployment Guide</h2>
          
          <p className="mb-6">
            This guide covers the deployment options and best practices for the Samsung EnnovateX AI Platform
            in various environments, from development to production.
          </p>
          
          <div className="mb-8">
            <h3 className="text-xl font-bold mb-2">Docker Deployment</h3>
            <p className="mb-4">
              The recommended deployment method is using Docker and Docker Compose, which provides a consistent
              environment across development, testing, and production.
            </p>
            
            <div className="bg-gray-800 text-white p-4 rounded-samsung overflow-x-auto mb-4">
              <pre className="whitespace-pre-wrap">
                <code>
                  # Production deployment with Docker Compose
                  docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
                </code>
              </pre>
            </div>
            
            <p>
              The production configuration includes additional settings for security, logging, and performance optimization.
            </p>
          </div>
          
          <div className="mb-8">
            <h3 className="text-xl font-bold mb-2">Kubernetes Deployment</h3>
            <p className="mb-4">
              For large-scale deployments, Kubernetes provides advanced orchestration capabilities.
              The platform includes Kubernetes manifests for easy deployment.
            </p>
            
            <div className="bg-gray-800 text-white p-4 rounded-samsung overflow-x-auto mb-4">
              <pre className="whitespace-pre-wrap">
                <code>
                  # Apply Kubernetes manifests
                  kubectl apply -f kubernetes/namespace.yaml
                  kubectl apply -f kubernetes/configmap.yaml
                  kubectl apply -f kubernetes/secrets.yaml
                  kubectl apply -f kubernetes/backend-deployment.yaml
                  kubectl apply -f kubernetes/frontend-deployment.yaml
                  kubectl apply -f kubernetes/service.yaml
                  kubectl apply -f kubernetes/ingress.yaml
                </code>
              </pre>
            </div>
            
            <p>
              The Kubernetes deployment includes horizontal pod autoscaling, resource limits, and health checks.
            </p>
          </div>
          
          <div className="mb-8">
            <h3 className="text-xl font-bold mb-2">Environment Configuration</h3>
            <p className="mb-4">
              The platform uses environment variables for configuration. These can be set in the .env file,
              Docker Compose files, or Kubernetes ConfigMaps and Secrets.
            </p>
            
            <div className="bg-gray-800 text-white p-4 rounded-samsung overflow-x-auto mb-4">
              <pre className="whitespace-pre-wrap">
                <code>
                  # Core settings
                  API_HOST=0.0.0.0
                  API_PORT=8000
                  API_WORKERS=4
                  DEBUG=false
                  
                  # Security
                  SECRET_KEY=your-production-secret-key
                  JWT_ALGORITHM=HS256
                  JWT_EXPIRY=3600
                  
                  # Database
                  DATABASE_URL=postgresql://user:password@db:5432/ennovatex
                  REDIS_URL=redis://redis:6379/0
                  
                  # Model settings
                  MODEL_CACHE_DIR=/app/model_cache
                  DEFAULT_DEVICE=cuda
                  MEMORY_LIMIT=16G
                </code>
              </pre>
            </div>
          </div>
          
          <div className="mb-8">
            <h3 className="text-xl font-bold mb-2">Security Considerations</h3>
            
            <div className="space-y-4">
              <div className="border border-red-200 bg-red-50 p-4 rounded-samsung">
                <h4 className="font-bold text-red-800">API Authentication</h4>
                <p className="text-sm">
                  Always enable JWT authentication in production environments and use HTTPS for all communications.
                  Rotate JWT secrets regularly and set appropriate token expiration times.
                </p>
              </div>
              
              <div className="border border-red-200 bg-red-50 p-4 rounded-samsung">
                <h4 className="font-bold text-red-800">Model Security</h4>
                <p className="text-sm">
                  Implement input validation and sanitization to prevent prompt injection attacks.
                  Consider using content filtering for user-generated inputs to models.
                </p>
              </div>
              
              <div className="border border-red-200 bg-red-50 p-4 rounded-samsung">
                <h4 className="font-bold text-red-800">Data Privacy</h4>
                <p className="text-sm">
                  Configure data retention policies and ensure compliance with relevant regulations.
                  Consider enabling the privacy-preserving mode for sensitive applications.
                </p>
              </div>
            </div>
          </div>
          
          <div>
            <h3 className="text-xl font-bold mb-2">Monitoring and Maintenance</h3>
            <p className="mb-4">
              Set up monitoring and alerting for the deployed platform. The platform exposes Prometheus metrics
              that can be integrated with monitoring systems like Grafana.
            </p>
            
            <div className="bg-gray-800 text-white p-4 rounded-samsung overflow-x-auto">
              <pre className="whitespace-pre-wrap">
                <code>{healthCheckExample}
                </code>
              </pre>
            </div>
          </div>
        </div>
      ),
      
      'faq': (
        <div>
          <h2 className="text-2xl font-bold mb-4">Frequently Asked Questions</h2>
          
          <div className="space-y-6">
            <div>
              <h3 className="text-lg font-semibold mb-2">What hardware is required to run the platform?</h3>
              <p>
                The minimum requirements depend on which models you plan to use. For development and testing with smaller models,
                a system with 16GB RAM and a modern CPU is sufficient. For production use with larger models, we recommend at least
                32GB RAM and NVIDIA GPUs with 8GB+ VRAM. See the <Link to="#" className="text-samsung-blue hover:underline" onClick={() => setActiveSection('performance')}>Performance</Link> section for detailed requirements.
              </p>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-2">Can I use my own custom models with the platform?</h3>
              <p>
                Yes, the adapter architecture is designed to make it easy to integrate custom models. You can create a custom adapter
                that implements the standard interface for the relevant modality. See the <Link to="#" className="text-samsung-blue hover:underline" onClick={() => setActiveSection('adapters')}>Adapters</Link> section for details on creating custom adapters.
              </p>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-2">How does the platform handle multiple concurrent requests?</h3>
              <p>
                The platform uses an asynchronous processing architecture with worker pools to handle multiple concurrent requests efficiently.
                You can configure the number of workers and batch size in the settings to optimize for your specific hardware and workload.
                For high-load scenarios, you can deploy multiple instances behind a load balancer.
              </p>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-2">Is the platform suitable for edge devices?</h3>
              <p>
                The core platform is designed for server deployment, but we provide a lightweight client SDK that can be used on edge devices.
                For direct deployment on edge devices, we recommend using our specialized EnnovateX Edge package, which includes optimized
                models for resource-constrained environments.
              </p>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-2">How is model versioning handled?</h3>
              <p>
                The platform includes a model registry that manages different versions of each model. You can specify which version to use
                in API requests, or rely on the default version configured for each adapter. The platform also supports A/B testing between
                different model versions to evaluate performance improvements.
              </p>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-2">What formats are supported for image, audio, and video inputs?</h3>
              <p>
                For images, the platform supports JPEG, PNG, WebP, and BMP formats. For audio, we support WAV, MP3, FLAC, and OGG formats.
                For video, we support MP4, WebM, and MOV formats. All inputs are automatically converted to the format required by the
                underlying models.
              </p>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-2">How can I monitor the performance of the platform?</h3>
              <p>
                The platform provides built-in monitoring through the <code className="bg-gray-100 px-1 py-0.5 rounded">/metrics</code> endpoint,
                which exposes Prometheus-compatible metrics. You can also use the dashboard to view real-time performance data and historical
                trends. For detailed analysis, you can enable the performance tracking feature which logs detailed information about each request.
              </p>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-2">Is there a rate limit for API requests?</h3>
              <p>
                By default, the platform includes configurable rate limiting to prevent resource exhaustion. You can adjust these limits
                in the configuration based on your hardware capabilities and usage patterns. For enterprise deployments, you can also
                implement custom rate limiting policies based on user roles or subscription tiers.
              </p>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-2">How is data privacy handled?</h3>
              <p>
                The platform processes data locally within your infrastructure and does not send data to external services. You can configure
                data retention policies to automatically delete processed data after a specified period. For sensitive applications, you can
                enable the privacy-preserving mode which implements additional safeguards such as input/output anonymization.
              </p>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-2">Can the platform work offline?</h3>
              <p>
                Yes, once the models are downloaded to your model cache directory, the platform can operate entirely offline. For initial
                setup and model downloads, an internet connection is required. You can also pre-download all required models and distribute
                them with your deployment package for air-gapped environments.
              </p>
            </div>
          </div>
        </div>
      </div>
    ),
  };
  
  return (
    <div className="py-8">
      <div className="samsung-container">
        <h1 className="text-3xl font-display font-bold mb-2">Documentation</h1>
        <p className="text-gray-600 mb-8">Comprehensive guides and references for the Samsung EnnovateX AI Platform.</p>
        
        <div className="flex flex-col md:flex-row gap-8">
          {/* Sidebar Navigation */}
          <div className="md:w-1/4">
            <div className="bg-white rounded-samsung shadow-samsung p-4 sticky top-24">
              <h2 className="font-bold text-lg mb-4">Contents</h2>
              <nav className="space-y-1">
                {sections.map((section) => (
                  <button
                    key={section.id}
                    onClick={() => setActiveSection(section.id)}
                    className={'block w-full text-left px-3 py-2 rounded-samsung transition ' + (activeSection === section.id ? 'bg-samsung-blue text-white' : 'hover:bg-gray-100 text-gray-700')}
                  >
                    {section.title}
                  </button>
                ))}
              </nav>
              
              <div className="mt-6 p-4 bg-gray-50 rounded-samsung">
                <h3 className="font-semibold mb-2">Need Help?</h3>
                <p className="text-sm text-gray-600 mb-3">
                  Can't find what you're looking for or have additional questions?
                </p>
                <a 
                  href="#" 
                  className="text-samsung-blue hover:underline text-sm flex items-center"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                  </svg>
                  Contact Support
                </a>
              </div>
            </div>
          </div>
          
          {/* Main Content */}
          <div className="md:w-3/4">
            <div className="bg-white rounded-samsung shadow-samsung p-6">
              {content[activeSection]}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DocumentationPage;
