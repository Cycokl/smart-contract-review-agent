"""
规则引擎模块
基于预定义规则进行合同条款分析
"""
import re
import logging
from typing import Dict, List, Any, Optional, Pattern
from src.rules.rule_templates import RuleTemplates

class RuleEngine:
    """
    规则引擎，使用预定义规则分析合同条款
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化规则引擎
        
        Args:
            config: 配置字典
        """
        self.logger = logging.getLogger(__name__)
        self.config = config
        
        # 加载规则模板
        self.rule_templates = RuleTemplates()
        
        # 编译正则表达式模式
        self.compiled_patterns = self._compile_patterns()
        
        # 风险权重配置
        self.risk_weights = config.get('risk_weights', {
            'critical_clause_missing': 90,
            'unbalanced_terms': 80,
            'excessive_liability': 85,
            'unfair_termination': 75,
            'ambiguous_language': 60,
            'compliance_issue': 95
        })
        
        self.logger.info("RuleEngine initialized with compiled patterns")
    
    def analyze_contract(
        self, 
        contract_text: str, 
        clauses: List[Dict], 
        contract_type: str = "general"
    ) -> Dict[str, Any]:
        """
        使用规则引擎分析合同
        
        Args:
            contract_text: 完整合同文本
            clauses: 已提取的条款列表
            contract_type: 合同类型
            
        Returns:
            规则分析结果
        """
        try:
            self.logger.info(f"Starting rule-based analysis for contract type: {contract_type}")
            
            # 1. 检查关键条款是否存在
            missing_clauses = self._check_missing_critical_clauses(clauses, contract_type)
            
            # 2. 分析条款内容
            clause_risks = self._analyze_clause_content(clauses, contract_type)
            
            # 3. 检查合规性
            compliance_issues = self._check_compliance(contract_text, contract_type)
            
            # 4. 计算整体风险评分
            risk_score = self._calculate_risk_score(missing_clauses, clause_risks, compliance_issues)
            
            # 5. 生成详细报告
            report = {
                'risk_score': risk_score,
                'risk_level': self._get_risk_level(risk_score),
                'missing_clauses': missing_clauses,
                'clause_risks': clause_risks,
                'compliance_issues': compliance_issues,
                'analysis_summary': self._generate_summary(
                    risk_score, missing_clauses, clause_risks, compliance_issues
                ),
                'rule_matches': len(clause_risks) + len(compliance_issues),
                'analysis_timestamp': self._get_timestamp()
            }
            
            self.logger.info(f"Rule-based analysis completed. Risk score: {risk_score}")
            return report
            
        except Exception as e:
            self.logger.error(f"Rule-based analysis failed: {str(e)}", exc_info=True)
            return self._get_error_report(str(e))
    
    def _compile_patterns(self) -> Dict[str, Pattern]:
        """编译正则表达式模式"""
        patterns = {}
        
        # 高风险关键词模式
        high_risk_keywords = [
            r'\b(unlimited liability|无限责任)\b',
            r'\b(indemnify|赔偿| indemnification)\b',
            r'\b(terminate immediately|立即终止| without notice)\b',
            r'\b(exclusive jurisdiction|专属管辖)\b',
            r'\b(automatic renewal|自动续约)\b',
            r'\b(penalty clause|违约金条款)\b',
            r'\b(force majeure|不可抗力)\b'
        ]
        
        for i, pattern in enumerate(high_risk_keywords):
            try:
                patterns[f'high_risk_{i}'] = re.compile(pattern, re.IGNORECASE)
            except re.error as e:
                self.logger.warning(f"Failed to compile pattern {pattern}: {str(e)}")
        
        return patterns
    
    def _check_missing_critical_clauses(
        self, 
        clauses: List[Dict], 
        contract_type: str
    ) -> List[Dict]:
        """检查缺失的关键条款"""
        missing_clauses = []
        
        # 获取合同类型对应的关键条款
        critical_clauses = self.rule_templates.get_critical_clauses(contract_type)
        
        # 检查已提取的条款中是否包含关键条款
        found_clause_types = {clause.get('type', '').lower() for clause in clauses}
        
        for clause_type in critical_clauses:
            if clause_type.lower() not in found_clause_types:
                risk_weight = self.risk_weights.get('critical_clause_missing', 90)
                missing_clauses.append({
                    'clause_type': clause_type,
                    'risk_score': risk_weight,
                    'recommendation': f'建议添加{clause_type}条款以保护双方权益',
                    'importance': 'critical'
                })
        
        return missing_clauses
    
    def _analyze_clause_content(
        self, 
        clauses: List[Dict], 
        contract_type: str
    ) -> List[Dict]:
        """分析条款内容风险"""
        clause_risks = []
        
        for clause in clauses:
            clause_text = clause.get('text', '')
            clause_type = clause.get('type', '').lower()
            clause_id = clause.get('id', f'clause_{len(clause_risks)}')
            
            # 1. 检查高风险关键词
            keyword_risks = self._check_high_risk_keywords(clause_text, clause_id)
            
            # 2. 检查条款平衡性
            balance_risks = self._check_clause_balance(clause_text, clause_type, clause_id)
            
            # 3. 检查模糊语言
            ambiguity_risks = self._check_ambiguous_language(clause_text, clause_id)
            
            # 合并风险
            all_risks = keyword_risks + balance_risks + ambiguity_risks
            
            if all_risks:
                clause_risks.extend(all_risks)
        
        return clause_risks
    
    def _check_high_risk_keywords(self, text: str, clause_id: str) -> List[Dict]:
        """检查高风险关键词"""
        risks = []
        
        for pattern_name, pattern in self.compiled_patterns.items():
            if pattern.search(text):
                risks.append({
                    'clause_id': clause_id,
                    'risk_type': 'high_risk_keyword',
                    'pattern_name': pattern_name,
                    'risk_score': 70,
                    'description': f'检测到高风险关键词匹配：{pattern_name}'
                })
        
        return risks
    
    def _check_clause_balance(self, text: str, clause_type: str, clause_id: str) -> List[Dict]:
        """检查条款平衡性"""
        risks = []
        
        # 检查责任不对等
        if 'liability' in clause_type or '责任' in clause_type:
            if 'unlimited' in text.lower() or '无限' in text.lower():
                risks.append({
                    'clause_id': clause_id,
                    'risk_type': 'excessive_liability',
                    'risk_score': 85,
                    'description': '责任条款不对等，存在无限责任风险'
                })
        
        # 检查终止条款
        if 'termination' in clause_type or '终止' in clause_type:
            if 'immediate' in text.lower() or '立即' in text.lower():
                risks.append({
                    'clause_id': clause_id,
                    'risk_type': 'unfair_termination',
                    'risk_score': 75,
                    'description': '终止条款过于严苛，缺乏合理通知期'
                })
        
        return risks
    
    def _check_ambiguous_language(self, text: str, clause_id: str) -> List[Dict]:
        """检查模糊语言"""
        risks = []
        
        ambiguous_terms = [
            r'\b(reasonable efforts|合理努力)\b',
            r'\b(as soon as possible|尽快)\b',
            r'\b(material adverse effect|重大不利影响)\b',
            r'\b(best efforts|最大努力)\b',
            r'\b(satisfactory to|令...满意)\b'
        ]
        
        for term in ambiguous_terms:
            if re.search(term, text, re.IGNORECASE):
                risks.append({
                    'clause_id': clause_id,
                    'risk_type': 'ambiguous_language',
                    'risk_score': 60,
                    'description': f'包含模糊表述：{term}'
                })
                break
        
        return risks
    
    def _check_compliance(self, text: str, contract_type: str) -> List[Dict]:
        """检查合规性问题"""
        compliance_issues = []
        
        # 基本合规检查
        if contract_type == 'employment' and 'non-compete' in text.lower():
            if 'compensation' not in text.lower() and 'consideration' not in text.lower():
                compliance_issues.append({
                    'issue_type': 'compliance_issue',
                    'description': '竞业限制条款缺少经济补偿，可能违反劳动法',
                    'risk_score': 95,
                    'legal_reference': '《劳动合同法》第二十三条'
                })
        
        return compliance_issues
    
    def _calculate_risk_score(
        self, 
        missing_clauses: List[Dict], 
        clause_risks: List[Dict],
        compliance_issues: List[Dict]
    ) -> float:
        """计算综合风险评分"""
        scores = []
        
        # 添加缺失条款的分数
        scores.extend([risk['risk_score'] for risk in missing_clauses])
        
        # 添加条款风险的分数
        scores.extend([risk['risk_score'] for risk in clause_risks])
        
        # 添加合规问题的分数
        scores.extend([issue['risk_score'] for issue in compliance_issues])
        
        if not scores:
            return 20  # 无风险
        
        # 计算加权平均
        avg_score = sum(scores) / len(scores)
        
        # 考虑风险数量的惩罚
        risk_count_penalty = min(30, len(scores) * 2)
        
        final_score = avg_score + risk_count_penalty
        return min(100, max(0, final_score))
    
    def _get_risk_level(self, risk_score: float) -> str:
        """获取风险等级"""
        if risk_score < 30:
            return "LOW"
        elif risk_score < 60:
            return "MEDIUM"
        elif risk_score < 80:
            return "HIGH"
        else:
            return "CRITICAL"
    
    def _generate_summary(
        self, 
        risk_score: float, 
        missing_clauses: List[Dict],
        clause_risks: List[Dict],
        compliance_issues: List[Dict]
    ) -> str:
        """生成分析摘要"""
        summary_parts = []
        
        if missing_clauses:
            summary_parts.append(f"缺少{len(missing_clauses)}个关键条款")
        if clause_risks:
            summary_parts.append(f"发现{len(clause_risks)}个条款风险")
        if compliance_issues:
            summary_parts.append(f"存在{len(compliance_issues)}个合规问题")
        
        if not summary_parts:
            return "合同条款完整，风险较低"
        
        base_summary = "，".join(summary_parts)
        risk_level = self._get_risk_level(risk_score)
        
        return f"{base_summary}。整体风险等级：{risk_level}"
    
    def _get_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def _get_error_report(self, error_message: str) -> Dict[str, Any]:
        """获取错误报告"""
        return {
            'risk_score': 50,
            'risk_level': 'MEDIUM',
            'analysis_summary': f'规则分析失败：{error_message}',
            'missing_clauses': [],
            'clause_risks': [],
            'compliance_issues': [],
            'rule_matches': 0,
            'analysis_timestamp': self._get_timestamp()
        }