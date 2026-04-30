"""
LLM集成模块
支持多种大语言模型的集成
"""
import os
import logging
from typing import Dict, Any, Optional, Union
from abc import ABC, abstractmethod

class LLMBase(ABC):
    """LLM基类"""
    
    @abstractmethod
    def generate_response(self, prompt: str) -> str:
        """生成响应"""
        pass
    
    @abstractmethod
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        pass

class OpenAILLM(LLMBase):
    """OpenAI LLM集成"""
    
    def __init__(self, config: Dict[str, Any]):
        self.logger = logging.getLogger(__name__)
        self.config = config
        
        # 获取API密钥
        self.api_key = config.get('api_key') or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not provided")
        
        # 配置参数
        self.model = config.get('model', 'gpt-4-turbo')
        self.max_tokens = config.get('max_tokens', 2000)
        self.temperature = config.get('temperature', 0.3)
        
        # 延迟导入以避免不必要的依赖
        try:
            import openai
            self.client = openai.OpenAI(api_key=self.api_key)
            self.logger.info(f"OpenAI client initialized with model: {self.model}")
        except ImportError:
            raise ImportError("openai package not installed. Please install it with: pip install openai")
        except Exception as e:
            raise Exception(f"Failed to initialize OpenAI client: {str(e)}")
    
    def generate_response(self, prompt: str) -> str:
        """生成响应"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a legal expert assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                response_format={"type": "json_object"}
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            self.logger.error(f"OpenAI API call failed: {str(e)}", exc_info=True)
            return self._get_fallback_response(prompt)
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return {
            'provider': 'openai',
            'model': self.model,
            'max_tokens': self.max_tokens,
            'temperature': self.temperature
        }
    
    def _get_fallback_response(self, prompt: str) -> str:
        """获取备用响应"""
        return """{
            "risk_score": 50,
            "risk_summary": "AI服务暂时不可用，使用默认风险评估",
            "identified_risks": [
                {
                    "risk_type": "service_unavailable",
                    "description": "AI分析服务暂时不可用，请稍后重试或联系技术支持",
                    "severity": 2,
                    "clause_reference": "all_clauses",
                    "recommendation": "建议人工复核合同"
                }
            ]
        }"""

class LLMIntegration:
    """LLM集成主类"""
    
    def __init__(self, config: Dict[str, Any]):
        self.logger = logging.getLogger(__name__)
        self.config = config
        
        # 选择LLM提供者
        provider = config.get('provider', 'openai').lower()
        
        if provider == 'openai':
            self.llm = OpenAILLM(config)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
        
        self.logger.info(f"LLMIntegration initialized with provider: {provider}")
    
    def generate_response(self, prompt: str) -> str:
        """生成响应"""
        return self.llm.generate_response(prompt)
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return self.llm.get_model_info()