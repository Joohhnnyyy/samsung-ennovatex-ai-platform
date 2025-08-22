import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import logging

logger = logging.getLogger(__name__)

class TextBackbone:
    """Text foundation model using an open-source LLM."""
    
    def __init__(self, model_name="TinyLlama/TinyLlama-1.1B-Chat-v1.0", device=None):
        """
        Initialize the text backbone model.
        
        Args:
            model_name: HuggingFace model identifier
            device: Device to load the model on (None for auto-detection)
        """
        self.model_name = model_name
        
        # Auto-detect device if not specified
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
            
        logger.info(f"Initializing TextBackbone with model {model_name} on {self.device}")
        
        try:
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                low_cpu_mem_usage=True
            ).to(self.device)
            
            logger.info(f"Successfully loaded {model_name}")
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {str(e)}")
            raise
    
    def generate(self, prompt, max_length=100, temperature=0.7):
        """
        Generate text based on the prompt.
        
        Args:
            prompt: Input text prompt
            max_length: Maximum length of generated text
            temperature: Sampling temperature (higher = more creative)
            
        Returns:
            Generated text response
        """
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
            
            # Generate text
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs["input_ids"],
                    max_length=max_length,
                    temperature=temperature,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode and return the generated text
            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            return generated_text
        
        except Exception as e:
            logger.error(f"Error in text generation: {str(e)}")
            raise
    
    def embed(self, text):
        """
        Generate embeddings for the input text.
        
        Args:
            text: Input text to embed
            
        Returns:
            Text embedding vector
        """
        try:
            inputs = self.tokenizer(text, return_tensors="pt", padding=True, truncation=True).to(self.device)
            
            # Get embeddings from the model's last hidden state
            with torch.no_grad():
                outputs = self.model(**inputs, output_hidden_states=True)
                
            # Use the last hidden state of the last token as the embedding
            # This is a simple approach; more sophisticated methods could be used
            last_hidden_state = outputs.hidden_states[-1]
            embedding = last_hidden_state.mean(dim=1).cpu().numpy()
            
            return embedding
        
        except Exception as e:
            logger.error(f"Error in text embedding: {str(e)}")
            raise
