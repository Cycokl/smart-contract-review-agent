"""
智能合同审查核心引擎
支持多维度风险分析、条款提取和合规检查
"""
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from src.core.risk_analyzer import RiskAnalyzer
from src.core.clause_extractor import ClauseExtractor
from src.rules.rule_engine import RuleEngine
from src.ai.llm_integration import LLMIntegration

class ContractReviewAgent:
    """
    智能合同审查Agent主类
    负责协调各个组件完成合同审查任务
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化审查Agent
        
        Args:
            config: 配置字典，包含各组件的配置参数
        """
        self.logger = logging.getLogger(__name__)
        self.config = config
        
        # 初始化各组件
        self.risk_analyzer = RiskAnalyzer(config.get('risk_analyzer', {}))
        self.clause_extractor = ClauseExtractor(config.get('clause_extractor', {}))
        self.rule_engine = RuleEngine(config.get('rule_engine', {}))
        self.llm_integration = LLMIntegration(config.get('llm', {}))
        
        self.logger.info("ContractReviewAgent initialized successfully")
    
    def review_contract(self, contract_text: str, contract_type: str = "general") -> Dict[str, Any]:
        """
        审查合同并返回详细报告
        
        Args:
            contract_text: 合同文本内容
            contract_type: 合同类型，用于加载特定规则集
            
        Returns:
            包含审查结果的字典
        """
        try:
            self.logger.info(f"Starting contract review for type: {contract_type}")
            
            # 1. 提取关键条款
            clauses = self.clause_extractor.extract_clauses(contract_text, contract_type)
            self.logger.debug(f"Extracted {len(clauses)} clauses")
            
            # 2. 基于规则的风险分析
            rule_based_results = self.rule_engine.analyze_contract(
                contract_text, clauses, contract_type
            )
            
            # 3. 基于AI的风险分析
            ai_based_results = self.risk_analyzer.analyze_with_ai(
                contract_text, clauses, contract_type
            )
            
            # 4. 融合分析结果
            final_report = self._generate_comprehensive_report(
                clauses, rule_based_results, ai_based_results, contract_type
            )
            
            self.logger.info("Contract review completed successfully")
            return final_report
            
        except Exception as e:
            self.logger.error(f"Contract review failed: {str(e)}", exc_info=True)
            return self._generate_error_report(str(e))
    
    def _generate_comprehensive_report(
        self, 
        clauses: List[Dict], 
        rule_results: Dict, 
        ai_results: Dict,
        contract_type: str
    ) -> Dict[str, Any]:
        """
        生成综合审查报告
        
        Args:
            clauses: 提取的条款列表
            rule_results: 基于规则的分析结果
            ai_results: 基于AI的分析结果
            contract_type: 合同类型
            
        Returns:
            综合审查报告
        """
        # 计算整体风险等级
        overall_risk_score = self._calculate_overall_risk(
            rule_results.get('risk_score', 0),
            ai_results.get('risk_score', 0)
        )
        
        # 识别高风险条款
        high_risk_clauses = self._identify_high_risk_clauses(
            clauses, rule_results, ai_results
        )
        
        # 生成改进建议
        improvement_suggestions = self._generate_improvement_suggestions(
            high_risk_clauses, contract_type
        )
        
        report = {
            'review_metadata': {
                'timestamp': datetime.now().isoformat(),
                'contract_type': contract_type,
                'analysis_version': '2.0.0',
                'components_used': [
                    'rule_engine',
                    'ai_risk_analyzer',
                    'clause_extractor'
                ]
            },
            'overall_assessment': {
                'risk_level': self._get_risk_level(overall_risk_score),
                'risk_score': overall_risk_score,
                'summary': self._generate_summary(overall_risk_score, len(high_risk_clauses))
            },
            'clause_analysis': {
                'total_clauses': len(clauses),
                'high_risk_clauses': len(high_risk_clauses),
                'clauses': clauses
            },
            'risk_analysis': {
                'rule_based': rule_results,
                'ai_based': ai_results,
                'high_risk_items': high_risk_clauses
            },
            'recommendations': {
                'improvement_suggestions': improvement_suggestions,
                'priority_actions': self._get_priority_actions(high_risk_clauses),
                'consultation_advice': self._get_consultation_advice(overall_risk_score)
            },
            'compliance_status': {
                'is_compliant': overall_risk_score < 70,
                'compliance_score': max(0, 100 - overall_risk_score)
            }
        }
        
        return report
    
    def _generate_error_report(self, error_message: str) -> Dict[str, Any]:
        """生成错误报告"""
        return {
            'review_metadata': {
                'timestamp': datetime.now().isoformat(),
                'status': 'error',
                'error_message': error_message
            },
            'overall_assessment': {
                'risk_level': 'UNKNOWN',
                'risk_score': 0,
                'summary': '审查过程中发生错误，请检查输入或联系技术支持'
            }
        }
    
    def _calculate_overall_risk(self, rule_score: float, ai_score: float) -> float:
        """计算综合风险评分"""
        # 权重分配：规则引擎 60%，AI分析 40%
        return (rule_score * 0.6) + (ai_score * 0.4)
    
    def _get_risk_level(self, risk_score: float) -> str:
        """根据风险评分确定风险等级"""
        if risk_score < 30:
            return "LOW"
        elif risk_score < 60:
            return "MEDIUM"
        elif risk_score < 80:
            return "HIGH"
        else:
            return "CRITICAL"
    
    def _identify_high_risk_clauses(
        self, 
        clauses: List[Dict], 
        rule_results: Dict, 
        ai_results: Dict
    ) -> List[Dict]:
        """识别高风险条款"""
        high_risk_clauses = []
        
        # 合并规则引擎和AI的风险识别结果
        for clause in clauses:
            clause_risk_score = 0
            
            # 从规则引擎结果中获取风险
            if 'clause_risks' in rule_results:
                for risk in rule_results['clause_risks']:
                    if risk['clause_id'] == clause.get('id'):
                        clause_risk_score = max(clause_risk_score, risk['risk_score'])
            
            # 从AI结果中获取风险
            if 'ai_risks' in ai_results:
                for risk in ai_results['ai_risks']:
                    if risk['clause_text'] in clause.get('text', ''):
                        clause_risk_score = max(clause_risk_score, risk['confidence'] * 100)
            
            # 如果风险评分超过阈值，标记为高风险
            if clause_risk_score >= 60:
                high_risk_clauses.append({
                    'clause': clause,
                    'risk_score': clause_risk_score,
                    'risk_level': self._get_risk_level(clause_risk_score),
                    'source': 'rule_engine' if clause_risk_score > 70 else 'ai_analysis'
                })
        
        return sorted(high_risk_clauses, key=lambda x: x['risk_score'], reverse=True)
    
    def _generate_improvement_suggestions(
        self, 
        high_risk_clauses: List[Dict], 
        contract_type: str
    ) -> List[Dict]:
        """生成改进建议"""
        suggestions = []
        
        for item in high_risk_clauses:
            clause = item['clause']
            risk_score = item['risk_score']
            
            suggestion = {
                'clause_id': clause.get('id'),
                'current_text': clause.get('text')[:200] + '...' if len(clause.get('text', '')) > 200 else clause.get('text'),
                'risk_level': item['risk_level'],
                'suggested_changes': [],
                'priority': 'HIGH' if risk_score > 80 else 'MEDIUM'
            }
            
            # 根据条款类型生成具体建议
            clause_type = clause.get('type', '').lower()
            if 'termination' in clause_type:
                suggestion['suggested_changes'] = [
                    "建议明确终止条件和通知期限",
                    "添加合理的过渡期条款",
                    "明确终止后的责任分担"
                ]
            elif 'liability' in clause_type or '责任' in clause_type:
                suggestion['suggested_changes'] = [
                    "建议设置责任上限",
                    "明确免责条款的适用范围",
                    "添加不可抗力条款"
                ]
            elif 'payment' in clause_type or '付款' in clause_type:
                suggestion['suggested_changes'] = [
                    "建议明确付款时间节点和条件",
                    "添加逾期付款的违约责任",
                    "明确发票开具要求"
                ]
            else:
                suggestion['suggested_changes'] = [
                    "建议咨询专业律师进行详细审查",
                    "考虑添加保护性条款",
                    "明确双方权利义务"
                ]
            
            suggestions.append(suggestion)
        
        return suggestions
    
    def _get_priority_actions(self, high_risk_clauses: List[Dict]) -> List[str]:
        """获取优先行动建议"""
        if not high_risk_clauses:
            return ["合同风险较低，可按常规流程推进"]
        
        actions = []
        critical_count = sum(1 for item in high_risk_clauses if item['risk_score'] > 80)
        high_count = sum(1 for item in high_risk_clauses if 60 <= item['risk_score'] <= 80)
        
        if critical_count > 0:
            actions.append(f"⚠️ 立即处理 {critical_count} 个关键风险条款")
        if high_count > 0:
            actions.append(f"⚠️ 重点审查 {high_count} 个高风险条款")
        
        actions.extend([
            "安排与法律顾问的专项讨论",
            "与对方协商修改高风险条款",
            "准备替代方案以备谈判"
        ])
        
        return actions
    
    def _get_consultation_advice(self, risk_score: float) -> str:
        """获取法律咨询建议"""
        if risk_score > 80:
            return "强烈建议：立即咨询专业律师，合同存在重大法律风险"
        elif risk_score > 60:
            return "建议咨询：合同存在较多风险点，建议在签署前由专业律师复核"
        elif risk_score > 40:
            return "可选咨询：合同风险可控，但建议对高风险条款进行专业咨询"
        else:
            return "风险较低：合同条款相对完善，可按常规流程处理"
    
    def _generate_summary(self, risk_score: float, high_risk_count: int) -> str:
        """生成审查摘要"""
        if risk_score > 80:
            return f"合同风险等级：严重 🔴。发现{high_risk_count}个高风险条款，需要全面修改和法律咨询。"
        elif risk_score > 60:
            return f"合同风险等级：高 🟠。发现{high_risk_count}个高风险条款，建议重点修改关键条款。"
        elif risk_score > 40:
            return f"合同风险等级：中等 🟡。发现{high_risk_count}个需要注意的条款，建议优化部分条款。"
        else:
            return f"合同风险等级：低 🟢。合同条款相对完善，风险可控。"