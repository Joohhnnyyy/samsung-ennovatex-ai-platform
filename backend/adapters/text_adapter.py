"""
Text Adapter for Samsung EnnovateX AI Platform

This module provides an adapter for text-based foundation models,
handling tasks like text generation, classification, embedding, and more.
"""

import time
import json
import logging
from typing import Dict, Any, List, Optional, Union, Tuple

# These imports would be used in a real implementation
# We're including them as placeholders to show what would be needed
try:
    import torch
    import transformers
    from transformers import AutoTokenizer, AutoModel, AutoModelForCausalLM, AutoModelForSequenceClassification
    HAS_DEPENDENCIES = True
except ImportError:
    HAS_DEPENDENCIES = False

class TextAdapter:
    """
    Adapter for text-based foundation models.
    
    This class provides methods to interact with text-based foundation models,
    handling tasks like text generation, classification, embedding, and more.
    
    Attributes:
        config (Dict[str, Any]): Configuration parameters
        logger: Logger instance
        models (Dict[str, Any]): Dictionary of loaded models
        tokenizers (Dict[str, Any]): Dictionary of loaded tokenizers
        metrics (Dict[str, Any]): Dictionary for tracking performance metrics
    """
    
    def __init__(self, config: Dict[str, Any], logger=None, model_manager=None):
        """
        Initialize the text adapter.
        
        Args:
            config: Configuration dictionary with settings
            logger: Logger instance for tracking operations
            model_manager: ModelManager instance for managing model loading/unloading
        """
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        self.model_manager = model_manager
        
        # Initialize model and tokenizer dictionaries
        self.models = {}
        self.tokenizers = {}
        
        # Initialize metrics tracking
        self.metrics = {
            "requests": 0,
            "errors": 0,
            "latency": [],
            "tokens_processed": 0,
            "memory_usage": []
        }
        
        # Check if required dependencies are available
        if not HAS_DEPENDENCIES:
            self.logger.warning("Required dependencies for TextAdapter are not installed")
        
        self.logger.info("TextAdapter initialized")
    
    def _get_model_and_tokenizer(self, model_name: str, task: str) -> Tuple[Any, Any]:
        """
        Get or load a model and tokenizer for a specific task.
        
        Args:
            model_name: Name of the model to use
            task: Task type ("generation", "classification", "embedding", etc.)
            
        Returns:
            Tuple of (model, tokenizer)
            
        Raises:
            ValueError: If the model cannot be loaded
        """
        # Use model manager if available
        if self.model_manager:
            model_key = f"text_{model_name}_{task}"
            model = self.model_manager.get_model(model_key)
            if model:
                # Model manager returns a dictionary with model and tokenizer
                return model["model"], model["tokenizer"]
        
        # Fall back to direct loading if model manager is not available or model not found
        model_key = f"{model_name}_{task}"
        if model_key in self.models and model_key in self.tokenizers:
            return self.models[model_key], self.tokenizers[model_key]
        
        try:
            # Load appropriate model based on task
            if task == "generation":
                tokenizer = AutoTokenizer.from_pretrained(model_name)
                model = AutoModelForCausalLM.from_pretrained(model_name)
            elif task == "classification":
                tokenizer = AutoTokenizer.from_pretrained(model_name)
                model = AutoModelForSequenceClassification.from_pretrained(model_name)
            elif task == "embedding":
                tokenizer = AutoTokenizer.from_pretrained(model_name)
                model = AutoModel.from_pretrained(model_name)
            else:
                # Default to base model
                tokenizer = AutoTokenizer.from_pretrained(model_name)
                model = AutoModel.from_pretrained(model_name)
            
            # Cache the model and tokenizer
            self.models[model_key] = model
            self.tokenizers[model_key] = tokenizer
            
            return model, tokenizer
            
        except Exception as e:
            self.logger.error(f"Error loading model {model_name} for task {task}: {str(e)}")
            self.metrics["errors"] += 1
            raise ValueError(f"Failed to load model {model_name} for task {task}: {str(e)}")
    
    def generate_text(self, prompt: str, model_name: Optional[str] = None, 
                     max_length: int = 100, **kwargs) -> Dict[str, Any]:
        """
        Generate text based on a prompt.
        
        Args:
            prompt: Input text prompt
            model_name: Name of the model to use (defaults to config default)
            max_length: Maximum length of generated text
            **kwargs: Additional generation parameters
            
        Returns:
            Dictionary with generated text and metadata
            
        Raises:
            ValueError: If text generation fails
        """
        start_time = time.time()
        self.metrics["requests"] += 1
        
        try:
            # Use default model if not specified
            if not model_name:
                model_name = self.config.get("default_text_model", "gpt-2")
            
            # Get model and tokenizer
            model, tokenizer = self._get_model_and_tokenizer(model_name, "generation")
            
            # Prepare input
            inputs = tokenizer(prompt, return_tensors="pt")
            input_length = len(inputs["input_ids"][0])
            self.metrics["tokens_processed"] += input_length
            
            # Generate text
            with torch.no_grad():
                outputs = model.generate(
                    inputs["input_ids"],
                    max_length=input_length + max_length,
                    **kwargs
                )
            
            # Decode output
            generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
            generated_text = generated_text[len(prompt):].strip()  # Remove the prompt from output
            
            # Track metrics
            latency = time.time() - start_time
            self.metrics["latency"].append(latency)
            
            # Get memory usage if possible
            if hasattr(torch.cuda, "memory_allocated") and torch.cuda.is_available():
                memory_usage = torch.cuda.memory_allocated() / 1024**2  # MB
                self.metrics["memory_usage"].append(memory_usage)
            
            # Log success
            self.logger.info(f"Text generation completed in {latency:.2f}s using {model_name}")
            
            return {
                "generated_text": generated_text,
                "model": model_name,
                "latency": latency,
                "prompt_length": input_length,
                "generated_length": len(outputs[0]) - input_length
            }
            
        except Exception as e:
            self.metrics["errors"] += 1
            self.logger.error(f"Text generation error: {str(e)}")
            raise ValueError(f"Failed to generate text: {str(e)}")
    
    def classify_text(self, text: str, model_name: Optional[str] = None, 
                     labels: Optional[List[str]] = None, **kwargs) -> Dict[str, Any]:
        """
        Classify text into categories.
        
        Args:
            text: Input text to classify
            model_name: Name of the model to use (defaults to config default)
            labels: Optional list of classification labels
            **kwargs: Additional classification parameters
            
        Returns:
            Dictionary with classification results and metadata
            
        Raises:
            ValueError: If classification fails
        """
        start_time = time.time()
        self.metrics["requests"] += 1
        
        try:
            # Use default model if not specified
            if not model_name:
                model_name = self.config.get("default_classification_model", "distilbert-base-uncased")
            
            # Get model and tokenizer
            model, tokenizer = self._get_model_and_tokenizer(model_name, "classification")
            
            # Prepare input
            inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
            input_length = len(inputs["input_ids"][0])
            self.metrics["tokens_processed"] += input_length
            
            # Get classification
            with torch.no_grad():
                outputs = model(**inputs)
                logits = outputs.logits
                probabilities = torch.nn.functional.softmax(logits, dim=1)[0]
                predictions = torch.argmax(probabilities, dim=0)
            
            # Map to labels if provided
            result = {}
            if labels and len(labels) == len(probabilities):
                result["labels"] = labels
                result["label"] = labels[predictions]
                result["probabilities"] = {labels[i]: float(probabilities[i]) for i in range(len(labels))}
            else:
                result["class_index"] = int(predictions)
                result["probabilities"] = [float(p) for p in probabilities]
            
            # Track metrics
            latency = time.time() - start_time
            self.metrics["latency"].append(latency)
            
            # Get memory usage if possible
            if hasattr(torch.cuda, "memory_allocated") and torch.cuda.is_available():
                memory_usage = torch.cuda.memory_allocated() / 1024**2  # MB
                self.metrics["memory_usage"].append(memory_usage)
            
            # Log success
            self.logger.info(f"Text classification completed in {latency:.2f}s using {model_name}")
            
            result.update({
                "model": model_name,
                "latency": latency,
                "text_length": input_length
            })
            
            return result
            
        except Exception as e:
            self.metrics["errors"] += 1
            self.logger.error(f"Text classification error: {str(e)}")
            raise ValueError(f"Failed to classify text: {str(e)}")
    
    def get_embedding(self, text: str, model_name: Optional[str] = None, 
                     pooling: str = "mean", **kwargs) -> Dict[str, Any]:
        """
        Get vector embedding for text.
        
        Args:
            text: Input text to embed
            model_name: Name of the model to use (defaults to config default)
            pooling: Pooling strategy ("mean", "max", "cls")
            **kwargs: Additional embedding parameters
            
        Returns:
            Dictionary with embedding vector and metadata
            
        Raises:
            ValueError: If embedding fails
        """
        start_time = time.time()
        self.metrics["requests"] += 1
        
        try:
            # Use default model if not specified
            if not model_name:
                model_name = self.config.get("default_embedding_model", "sentence-transformers/all-MiniLM-L6-v2")
            
            # Get model and tokenizer
            model, tokenizer = self._get_model_and_tokenizer(model_name, "embedding")
            
            # Prepare input
            inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
            input_length = len(inputs["input_ids"][0])
            self.metrics["tokens_processed"] += input_length
            
            # Get embeddings
            with torch.no_grad():
                outputs = model(**inputs)
                # Get the hidden states from the last layer
                embeddings = outputs.last_hidden_state
            
            # Apply pooling strategy
            if pooling == "mean":
                # Mean pooling
                attention_mask = inputs["attention_mask"]
                mask = attention_mask.unsqueeze(-1).expand(embeddings.size()).float()
                masked_embeddings = embeddings * mask
                summed = torch.sum(masked_embeddings, 1)
                counts = torch.clamp(torch.sum(mask, 1), min=1e-9)
                pooled_embedding = summed / counts
            elif pooling == "max":
                # Max pooling
                attention_mask = inputs["attention_mask"]
                mask = attention_mask.unsqueeze(-1).expand(embeddings.size()).float()
                masked_embeddings = embeddings * mask
                pooled_embedding, _ = torch.max(masked_embeddings, dim=1)
            elif pooling == "cls":
                # CLS token pooling
                pooled_embedding = embeddings[:, 0]
            else:
                # Default to mean pooling
                attention_mask = inputs["attention_mask"]
                mask = attention_mask.unsqueeze(-1).expand(embeddings.size()).float()
                masked_embeddings = embeddings * mask
                summed = torch.sum(masked_embeddings, 1)
                counts = torch.clamp(torch.sum(mask, 1), min=1e-9)
                pooled_embedding = summed / counts
            
            # Convert to list for JSON serialization
            embedding_list = pooled_embedding[0].tolist()
            
            # Track metrics
            latency = time.time() - start_time
            self.metrics["latency"].append(latency)
            
            # Get memory usage if possible
            if hasattr(torch.cuda, "memory_allocated") and torch.cuda.is_available():
                memory_usage = torch.cuda.memory_allocated() / 1024**2  # MB
                self.metrics["memory_usage"].append(memory_usage)
            
            # Log success
            self.logger.info(f"Text embedding completed in {latency:.2f}s using {model_name}")
            
            return {
                "embedding": embedding_list,
                "dimensions": len(embedding_list),
                "model": model_name,
                "pooling": pooling,
                "latency": latency,
                "text_length": input_length
            }
            
        except Exception as e:
            self.metrics["errors"] += 1
            self.logger.error(f"Text embedding error: {str(e)}")
            raise ValueError(f"Failed to get text embedding: {str(e)}")
    
    def analyze_sentiment(self, text: str, model_name: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        Analyze sentiment of text.
        
        Args:
            text: Input text to analyze
            model_name: Name of the model to use (defaults to config default)
            **kwargs: Additional sentiment analysis parameters
            
        Returns:
            Dictionary with sentiment analysis results and metadata
            
        Raises:
            ValueError: If sentiment analysis fails
        """
        # For sentiment analysis, we'll use a classification model with specific labels
        labels = ["negative", "neutral", "positive"]
        
        # Use default sentiment model if not specified
        if not model_name:
            model_name = self.config.get("default_sentiment_model", "distilbert-base-uncased-finetuned-sst-2-english")
        
        # Use the classification method with sentiment-specific labels
        result = self.classify_text(text, model_name=model_name, labels=labels, **kwargs)
        
        # Add sentiment-specific information
        if "label" in result:
            result["sentiment"] = result["label"]
        elif "probabilities" in result and isinstance(result["probabilities"], list):
            # Map class index to sentiment
            sentiments = ["negative", "neutral", "positive"]
            if result["class_index"] < len(sentiments):
                result["sentiment"] = sentiments[result["class_index"]]
        
        return result
    
    def extract_keywords(self, text: str, model_name: Optional[str] = None, 
                        top_n: int = 5, **kwargs) -> Dict[str, Any]:
        """
        Extract keywords from text.
        
        Args:
            text: Input text to analyze
            model_name: Name of the model to use (defaults to config default)
            top_n: Number of top keywords to extract
            **kwargs: Additional keyword extraction parameters
            
        Returns:
            Dictionary with extracted keywords and metadata
            
        Raises:
            ValueError: If keyword extraction fails
        """
        start_time = time.time()
        self.metrics["requests"] += 1
        
        try:
            # Use default model if not specified
            if not model_name:
                model_name = self.config.get("default_keyword_model", "distilbert-base-uncased")
            
            # Get model and tokenizer
            model, tokenizer = self._get_model_and_tokenizer(model_name, "embedding")
            
            # Tokenize the text
            tokens = tokenizer.tokenize(text)
            input_length = len(tokens)
            self.metrics["tokens_processed"] += input_length
            
            # Simple keyword extraction based on token importance
            # In a real implementation, this would use more sophisticated methods
            # like TF-IDF, TextRank, or YAKE
            
            # Remove stopwords and punctuation
            stopwords = set(["the", "a", "an", "and", "or", "but", "is", "are", "was", "were", 
                           "in", "on", "at", "to", "for", "with", "by", "about", "of"])
            filtered_tokens = [token for token in tokens if token.lower() not in stopwords 
                             and token.isalnum() and len(token) > 2]
            
            # Count token frequencies
            token_counts = {}
            for token in filtered_tokens:
                token = token.lower()
                if token in token_counts:
                    token_counts[token] += 1
                else:
                    token_counts[token] = 1
            
            # Sort by frequency
            sorted_tokens = sorted(token_counts.items(), key=lambda x: x[1], reverse=True)
            
            # Get top N keywords
            keywords = sorted_tokens[:top_n]
            
            # Track metrics
            latency = time.time() - start_time
            self.metrics["latency"].append(latency)
            
            # Log success
            self.logger.info(f"Keyword extraction completed in {latency:.2f}s")
            
            return {
                "keywords": [{
                    "keyword": kw[0],
                    "score": kw[1] / max(1, len(filtered_tokens))  # Normalize by token count
                } for kw in keywords],
                "model": model_name,
                "latency": latency,
                "text_length": input_length
            }
            
        except Exception as e:
            self.metrics["errors"] += 1
            self.logger.error(f"Keyword extraction error: {str(e)}")
            raise ValueError(f"Failed to extract keywords: {str(e)}")
    
    def summarize_text(self, text: str, model_name: Optional[str] = None, 
                      max_length: int = 100, min_length: int = 30, **kwargs) -> Dict[str, Any]:
        """
        Generate a summary of the input text.
        
        Args:
            text: Input text to summarize
            model_name: Name of the model to use (defaults to config default)
            max_length: Maximum length of the summary
            min_length: Minimum length of the summary
            **kwargs: Additional summarization parameters
            
        Returns:
            Dictionary with summary and metadata
            
        Raises:
            ValueError: If summarization fails
        """
        start_time = time.time()
        self.metrics["requests"] += 1
        
        try:
            # Use default model if not specified
            if not model_name:
                model_name = self.config.get("default_summarization_model", "facebook/bart-large-cnn")
            
            # Get model and tokenizer
            model, tokenizer = self._get_model_and_tokenizer(model_name, "generation")
            
            # Prepare input
            inputs = tokenizer(text, return_tensors="pt", max_length=1024, truncation=True)
            input_length = len(inputs["input_ids"][0])
            self.metrics["tokens_processed"] += input_length
            
            # Generate summary
            with torch.no_grad():
                summary_ids = model.generate(
                    inputs["input_ids"],
                    max_length=max_length,
                    min_length=min_length,
                    num_beams=4,
                    early_stopping=True,
                    **kwargs
                )
            
            # Decode summary
            summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
            # Track metrics
            latency = time.time() - start_time
            self.metrics["latency"].append(latency)
            
            # Get memory usage if possible
            if hasattr(torch.cuda, "memory_allocated") and torch.cuda.is_available():
                memory_usage = torch.cuda.memory_allocated() / 1024**2  # MB
                self.metrics["memory_usage"].append(memory_usage)
            
            # Log success
            self.logger.info(f"Text summarization completed in {latency:.2f}s using {model_name}")
            
            return {
                "summary": summary,
                "model": model_name,
                "latency": latency,
                "input_length": input_length,
                "summary_length": len(summary)
            }
            
        except Exception as e:
            self.metrics["errors"] += 1
            self.logger.error(f"Text summarization error: {str(e)}")
            raise ValueError(f"Failed to summarize text: {str(e)}")
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get performance metrics for the text adapter.
        
        Returns:
            Dictionary with performance metrics
        """
        metrics = self.metrics.copy()
        
        # Calculate average latency
        if metrics["latency"]:
            metrics["avg_latency"] = sum(metrics["latency"]) / len(metrics["latency"])
        else:
            metrics["avg_latency"] = 0
        
        # Calculate average memory usage
        if metrics["memory_usage"]:
            metrics["avg_memory_usage"] = sum(metrics["memory_usage"]) / len(metrics["memory_usage"])
        else:
            metrics["avg_memory_usage"] = 0
        
        # Calculate success rate
        total_requests = metrics["requests"]
        if total_requests > 0:
            metrics["success_rate"] = (total_requests - metrics["errors"]) / total_requests
        else:
            metrics["success_rate"] = 0
        
        return metrics
    
    def reset_metrics(self) -> None:
        """
        Reset performance metrics.
        """
        self.metrics = {
            "requests": 0,
            "errors": 0,
            "latency": [],
            "tokens_processed": 0,
            "memory_usage": []
        }
        self.logger.info("Reset TextAdapter metrics")
    
    def update_config(self, new_config: Dict[str, Any]) -> None:
        """
        Update the adapter configuration.
        
        Args:
            new_config: New configuration parameters
        """
        self.config.update(new_config)
        self.logger.info(f"Updated TextAdapter config")
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get the current adapter configuration.
        
        Returns:
            Current configuration dictionary
        """
        return self.config.copy()
    
    def unload_models(self) -> None:
        """
        Unload all models to free memory.
        """
        self.models = {}
        self.tokenizers = {}
        
        # Force garbage collection to free memory
        import gc
        gc.collect()
        
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        self.logger.info("Unloaded all TextAdapter models")
