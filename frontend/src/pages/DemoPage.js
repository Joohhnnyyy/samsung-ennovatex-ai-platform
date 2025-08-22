import React, { useState } from 'react';
import { useDropzone } from 'react-dropzone';

const DemoPage = () => {
  const [activeTab, setActiveTab] = useState('text');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  
  // Text demo state
  const [textInput, setTextInput] = useState('');
  const [textTask, setTextTask] = useState('generation');
  
  // Image demo state
  const [imageFile, setImageFile] = useState(null);
  const [imageTask, setImageTask] = useState('classification');
  const [imagePreview, setImagePreview] = useState(null);
  
  // Audio demo state
  const [audioFile, setAudioFile] = useState(null);
  const [audioTask, setAudioTask] = useState('transcription');
  
  // Video demo state
  const [videoFile, setVideoFile] = useState(null);
  const [videoTask, setVideoTask] = useState('action_recognition');
  const [videoPreview, setVideoPreview] = useState(null);
  
  // Multimodal demo state
  const [multimodalInputs, setMultimodalInputs] = useState({
    text: '',
    image: null,
    audio: null,
    video: null
  });
  
  // Image dropzone
  const { getRootProps: getImageRootProps, getInputProps: getImageInputProps } = useDropzone({
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.gif']
    },
    maxFiles: 1,
    onDrop: acceptedFiles => {
      const file = acceptedFiles[0];
      setImageFile(file);
      
      // Create preview
      const reader = new FileReader();
      reader.onload = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  });
  
  // Audio dropzone
  const { getRootProps: getAudioRootProps, getInputProps: getAudioInputProps } = useDropzone({
    accept: {
      'audio/*': ['.mp3', '.wav', '.ogg']
    },
    maxFiles: 1,
    onDrop: acceptedFiles => {
      setAudioFile(acceptedFiles[0]);
    }
  });
  
  // Video dropzone
  const { getRootProps: getVideoRootProps, getInputProps: getVideoInputProps } = useDropzone({
    accept: {
      'video/*': ['.mp4', '.webm', '.mov']
    },
    maxFiles: 1,
    onDrop: acceptedFiles => {
      const file = acceptedFiles[0];
      setVideoFile(file);
      
      // Create preview (just show the file name for now)
      setVideoPreview(file.name);
    }
  });
  
  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResults(null);
    
    try {
      // In a real implementation, this would call the backend API
      // For now, we'll simulate a response after a delay
      setTimeout(() => {
        let mockResult;
        
        switch (activeTab) {
          case 'text':
            mockResult = getMockTextResult(textInput, textTask);
            break;
          case 'image':
            mockResult = getMockImageResult(imageTask);
            break;
          case 'audio':
            mockResult = getMockAudioResult(audioTask);
            break;
          case 'video':
            mockResult = getMockVideoResult(videoTask);
            break;
          case 'multimodal':
            mockResult = getMockMultimodalResult();
            break;
          default:
            mockResult = { error: 'Invalid tab selected' };
        }
        
        setResults(mockResult);
        setLoading(false);
      }, 1500);
      
    } catch (error) {
      console.error('Error processing request:', error);
      setResults({ error: 'An error occurred while processing your request.' });
      setLoading(false);
    }
  };
  
  // Mock result generators
  const getMockTextResult = (input, task) => {
    switch (task) {
      case 'generation':
        return {
          generated_text: `Here is a response to "${input}": Samsung EnnovateX AI Platform provides state-of-the-art multimodal capabilities for enterprise applications. The platform integrates seamlessly with existing systems while providing advanced AI features.`
        };
      case 'classification':
        return {
          categories: [
            { label: 'Technology', confidence: 0.87 },
            { label: 'Business', confidence: 0.65 },
            { label: 'Innovation', confidence: 0.58 }
          ]
        };
      case 'embedding':
        return {
          embedding: [0.023, -0.11, 0.27, 0.84, -0.56, 0.41, 0.023, -0.11, 0.27, 0.84],
          dimensions: 10,
          model: 'samsung-text-embedding-001'
        };
      default:
        return { error: 'Invalid task selected' };
    }
  };
  
  const getMockImageResult = (task) => {
    switch (task) {
      case 'classification':
        return {
          classifications: [
            { label: 'smartphone', confidence: 0.92 },
            { label: 'electronics', confidence: 0.87 },
            { label: 'device', confidence: 0.76 }
          ]
        };
      case 'object_detection':
        return {
          objects: [
            { label: 'smartphone', confidence: 0.94, bbox: [10, 15, 200, 300] },
            { label: 'person', confidence: 0.87, bbox: [250, 30, 400, 550] }
          ]
        };
      case 'segmentation':
        return {
          segments: [
            { label: 'smartphone', confidence: 0.91, mask_percentage: 0.35 },
            { label: 'background', confidence: 0.98, mask_percentage: 0.65 }
          ]
        };
      default:
        return { error: 'Invalid task selected' };
    }
  };
  
  const getMockAudioResult = (task) => {
    switch (task) {
      case 'transcription':
        return {
          transcription: 'Experience the next generation of Samsung technology with EnnovateX AI Platform.',
          confidence: 0.89
        };
      case 'classification':
        return {
          classifications: [
            { label: 'speech', confidence: 0.95 },
            { label: 'male_voice', confidence: 0.82 },
            { label: 'indoor', confidence: 0.67 }
          ]
        };
      default:
        return { error: 'Invalid task selected' };
    }
  };
  
  const getMockVideoResult = (task) => {
    switch (task) {
      case 'action_recognition':
        return {
          actions: [
            { label: 'person_walking', confidence: 0.88, timestamp: '0:01-0:05' },
            { label: 'person_talking', confidence: 0.92, timestamp: '0:06-0:12' },
            { label: 'showing_product', confidence: 0.85, timestamp: '0:13-0:20' }
          ]
        };
      case 'object_tracking':
        return {
          tracks: [
            { object_id: 1, label: 'person', confidence: 0.91, frames: 45 },
            { object_id: 2, label: 'smartphone', confidence: 0.87, frames: 30 }
          ]
        };
      default:
        return { error: 'Invalid task selected' };
    }
  };
  
  const getMockMultimodalResult = () => {
    return {
      combined_analysis: {
        summary: 'The image shows a Samsung smartphone with the text describing its AI capabilities. The overall sentiment is positive and the content is focused on technology innovation.',
        confidence: 0.89,
        modalities_used: ['text', 'image']
      },
      individual_results: {
        text: { sentiment: 'positive', topics: ['technology', 'AI', 'innovation'] },
        image: { objects: ['smartphone', 'hand', 'display'], scene: 'indoor' }
      }
    };
  };
  
  // Render result section
  const renderResults = () => {
    if (!results) return null;
    
    if (results.error) {
      return (
        <div className="bg-red-50 border border-red-200 text-red-800 rounded-samsung p-4 mt-6">
          <p className="font-medium">Error</p>
          <p>{results.error}</p>
        </div>
      );
    }
    
    return (
      <div className="bg-green-50 border border-green-200 text-gray-800 rounded-samsung p-4 mt-6">
        <h3 className="font-bold text-lg mb-2">Results</h3>
        <pre className="bg-white p-4 rounded overflow-auto max-h-60">
          {JSON.stringify(results, null, 2)}
        </pre>
      </div>
    );
  };
  
  return (
    <div className="py-8">
      <div className="samsung-container">
        <h1 className="text-3xl font-display font-bold mb-2">EnnovateX AI Demo</h1>
        <p className="text-gray-600 mb-8">Experience the power of Samsung's multimodal AI platform.</p>
        
        {/* Tab Navigation */}
        <div className="border-b border-gray-200 mb-6">
          <nav className="-mb-px flex space-x-8">
            {['text', 'image', 'audio', 'video', 'multimodal'].map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`${activeTab === tab
                  ? 'border-samsung-blue text-samsung-blue'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm capitalize`}
              >
                {tab}
              </button>
            ))}
          </nav>
        </div>
        
        {/* Tab Content */}
        <div className="bg-white rounded-samsung shadow-samsung p-6">
          <form onSubmit={handleSubmit}>
            {/* Text Tab */}
            {activeTab === 'text' && (
              <div>
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Task</label>
                  <select
                    value={textTask}
                    onChange={(e) => setTextTask(e.target.value)}
                    className="samsung-input w-full"
                  >
                    <option value="generation">Text Generation</option>
                    <option value="classification">Text Classification</option>
                    <option value="embedding">Text Embedding</option>
                  </select>
                </div>
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Input Text</label>
                  <textarea
                    value={textInput}
                    onChange={(e) => setTextInput(e.target.value)}
                    className="samsung-input w-full h-32"
                    placeholder="Enter text here..."
                    required
                  />
                </div>
              </div>
            )}
            
            {/* Image Tab */}
            {activeTab === 'image' && (
              <div>
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Task</label>
                  <select
                    value={imageTask}
                    onChange={(e) => setImageTask(e.target.value)}
                    className="samsung-input w-full"
                  >
                    <option value="classification">Image Classification</option>
                    <option value="object_detection">Object Detection</option>
                    <option value="segmentation">Image Segmentation</option>
                  </select>
                </div>
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Upload Image</label>
                  <div 
                    {...getImageRootProps()} 
                    className="border-2 border-dashed border-gray-300 rounded-samsung p-6 text-center cursor-pointer hover:bg-gray-50"
                  >
                    <input {...getImageInputProps()} />
                    {imagePreview ? (
                      <img src={imagePreview} alt="Preview" className="max-h-40 mx-auto" />
                    ) : (
                      <p className="text-gray-500">Drag & drop an image here, or click to select</p>
                    )}
                  </div>
                </div>
              </div>
            )}
            
            {/* Audio Tab */}
            {activeTab === 'audio' && (
              <div>
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Task</label>
                  <select
                    value={audioTask}
                    onChange={(e) => setAudioTask(e.target.value)}
                    className="samsung-input w-full"
                  >
                    <option value="transcription">Speech Transcription</option>
                    <option value="classification">Audio Classification</option>
                  </select>
                </div>
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Upload Audio</label>
                  <div 
                    {...getAudioRootProps()} 
                    className="border-2 border-dashed border-gray-300 rounded-samsung p-6 text-center cursor-pointer hover:bg-gray-50"
                  >
                    <input {...getAudioInputProps()} />
                    {audioFile ? (
                      <p className="text-samsung-blue">{audioFile.name}</p>
                    ) : (
                      <p className="text-gray-500">Drag & drop an audio file here, or click to select</p>
                    )}
                  </div>
                </div>
              </div>
            )}
            
            {/* Video Tab */}
            {activeTab === 'video' && (
              <div>
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Task</label>
                  <select
                    value={videoTask}
                    onChange={(e) => setVideoTask(e.target.value)}
                    className="samsung-input w-full"
                  >
                    <option value="action_recognition">Action Recognition</option>
                    <option value="object_tracking">Object Tracking</option>
                  </select>
                </div>
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Upload Video</label>
                  <div 
                    {...getVideoRootProps()} 
                    className="border-2 border-dashed border-gray-300 rounded-samsung p-6 text-center cursor-pointer hover:bg-gray-50"
                  >
                    <input {...getVideoInputProps()} />
                    {videoPreview ? (
                      <p className="text-samsung-blue">{videoPreview}</p>
                    ) : (
                      <p className="text-gray-500">Drag & drop a video file here, or click to select</p>
                    )}
                  </div>
                </div>
              </div>
            )}
            
            {/* Multimodal Tab */}
            {activeTab === 'multimodal' && (
              <div>
                <p className="text-sm text-gray-600 mb-4">
                  Combine multiple modalities for enhanced AI understanding. 
                  Add at least two different input types.
                </p>
                
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Text Input (Optional)</label>
                  <textarea
                    value={multimodalInputs.text}
                    onChange={(e) => setMultimodalInputs({...multimodalInputs, text: e.target.value})}
                    className="samsung-input w-full h-20"
                    placeholder="Enter text here..."
                  />
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Image (Optional)</label>
                    <div 
                      {...getImageRootProps()} 
                      className="border-2 border-dashed border-gray-300 rounded-samsung p-4 text-center cursor-pointer hover:bg-gray-50 h-32 flex items-center justify-center"
                    >
                      <input {...getImageInputProps()} />
                      {imagePreview ? (
                        <img src={imagePreview} alt="Preview" className="max-h-24 mx-auto" />
                      ) : (
                        <p className="text-gray-500 text-xs">Add image</p>
                      )}
                    </div>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Audio (Optional)</label>
                    <div 
                      {...getAudioRootProps()} 
                      className="border-2 border-dashed border-gray-300 rounded-samsung p-4 text-center cursor-pointer hover:bg-gray-50 h-32 flex items-center justify-center"
                    >
                      <input {...getAudioInputProps()} />
                      {audioFile ? (
                        <p className="text-samsung-blue text-xs">{audioFile.name}</p>
                      ) : (
                        <p className="text-gray-500 text-xs">Add audio</p>
                      )}
                    </div>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Video (Optional)</label>
                    <div 
                      {...getVideoRootProps()} 
                      className="border-2 border-dashed border-gray-300 rounded-samsung p-4 text-center cursor-pointer hover:bg-gray-50 h-32 flex items-center justify-center"
                    >
                      <input {...getVideoInputProps()} />
                      {videoPreview ? (
                        <p className="text-samsung-blue text-xs">{videoPreview}</p>
                      ) : (
                        <p className="text-gray-500 text-xs">Add video</p>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            )}
            
            <div className="mt-6">
              <button 
                type="submit" 
                className="samsung-button w-full"
                disabled={loading}
              >
                {loading ? (
                  <span className="flex items-center justify-center">
                    <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Processing...
                  </span>
                ) : 'Process with AI'}
              </button>
            </div>
          </form>
          
          {/* Results Section */}
          {renderResults()}
        </div>
      </div>
    </div>
  );
};

export default DemoPage;
