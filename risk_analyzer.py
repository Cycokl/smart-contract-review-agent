"""
AI驱动的风险分析模块
使用LLM进行深度风险识别和分析
"""
import logging
from typing import Dict, List, Any, Optional
from src.ai.llm_integration import LLMIntegration

class RiskAnalyzer:
    """
    风险分析器，使用AI技术识别合同中的潜在风险
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化风险分析器
        
        Args:
            config: 配置字典
        """
        self.logger = logging.getLogger(__name__)
        self.config = config
        
        # 初始化LLM集成
        self.llm = LLMIntegration(config.get('llm', {}))
        
        # 风险识别提示模板
        self.risk_prompt_template = """
        你是一位资深法律专家，专门审查商业合同。请仔细分析以下合同条款，识别潜在的法律风险、商业风险和合规风险。

        审查要点：
        1. 权利义务是否平衡
        2. 责任限制是否合理
        3. 终止条件是否明确
        4. 争议解决机制是否完善
        5. 是否存在霸王条款
        6. 是否符合相关法律法规
        7. 是否存在模糊不清的表述

        合同类型：{contract_type}
        合同条款：
        {contract_text}

        请以JSON格式返回分析结果，包含以下字段：
        - risk_score: 整体风险评分（0-100，分数越高风险越大）
        - risk_summary: 风险概述（100字以内）
        - identified_risks: 识别出的具体风险列表，每个风险包含：
          * risk_type: 风险类型
          * description: 风险描述
          * severity: 严重程度（1-5）
          * clause_reference: 相关条款
          * recommendation: 建议
        - compliance_issues: 合规性问题列表
        """
        
        self.logger.info("RiskAnalyzer initialized")
    
    def analyze_with_ai(
        self, 
        contract_text: str, 
        clauses: List[Dict], 
        contract_type: str = "general"
    ) -> Dict[str, Any]:
        """
        使用AI分析合同风险
        
        Args:
            contract_text: 完整合同文本
            clauses: 已提取的条款列表
            contract_type: 合同类型
            
        Returns:
            风险分析结果
        """
        try:
            self.logger.info(f"Starting AI risk analysis for contract type: {contract_type}")
            
            # 准备提示
            prompt = self.risk_prompt_template.format(
                contract_type=contract_type,
                contract_text=contract_text[:2000]  # 限制文本长度
            )
            
            # 调用LLM
            response = self.llm.generate_response(prompt)
            
            # 解析结果
            analysis_result = self._parse_ai_response(response)
            
            # 添加元数据
            analysis_result['analysis_method'] = 'ai_llm'
            analysis_result['confidence_score'] = self._calculate_confidence(analysis_result)
            analysis_result['processing_time'] = 'real-time'
            
            self.logger.info("AI risk analysis completed successfully")
            return analysis_result
            
        except Exception as e:
            self.logger.error(f"AI risk analysis failed: {str(e)}", exc_info=True)
            return self._get_default_analysis()
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """解析AI响应"""
        try:
            # 尝试解析JSON
            import json
            result = json.loads(response)
            
            # 验证必要字段
            required_fields = ['risk_score', 'risk_summary', 'identified_risks']
            for field in required_fields:
                if field not in result:
                    result[field] = self._get_default_value(field)
            
            return result
            
        except json.JSONDecodeError:
            self.logger.warning("Failed to parse AI response as JSON, using fallback analysis")
            return self._get_default_analysis()
    
    def _calculate_confidence(self, analysis_result: Dict) -> float:
        """计算分析结果的置信度"""
        risk_score = analysis_result.get('risk_score', 50)
        risk_count = len(analysis_result.get('identified_risks', []))
        
        # 基于风险数量和评分计算置信度
        base_confidence = 0.8  # 基础置信度
        
        if risk_count > 5:
            base_confidence += 0.1
        elif risk_count < 2:
            base_confidence -= 0.2
        
        if risk_score > 80 or risk_score < 20:
            base_confidence += 0.05
        
        return min(1.0, max(0.5, base_confidence))
    
    def _get_default_analysis(self) -> Dict[str, Any]:
        """获取默认分析结果"""
        return {
            'risk_score': 50,
            'risk_summary': 'AI分析失败，使用默认风险评估',
            'identified_risks': [
                {
                    'risk_type': 'analysis_failure',
                    'description': 'AI风险分析未能完成，请手动审查',
                    'severity': 3,
                    'clause_reference': 'all_clauses',
                    'recommendation': '建议人工复核合同'
                }
            ],
            'compliance_issues': [],
            'confidence_score': 0.3
        }
    
    def _get_default_value(self, field: str) -> Any:
        """获取字段的默认值"""
        defaults = {
            'risk_score': 50,
            'risk_summary': '风险分析结果不完整',
            'identified_risks': [],
            'compliance_issues': []
        }
        return defaults.get(field, None)