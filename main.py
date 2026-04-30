"""
智能合同审查Agent主程序
提供命令行接口和API服务
"""
import os
import sys
import json
import logging
import argparse
from typing import Dict, Any, Optional
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.contract_reviewer import ContractReviewAgent
from src.utils.logging_config import setup_logging
from src.utils.file_processor import FileProcessor

def load_config() -> Dict[str, Any]:
    """加载配置"""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.yaml')
    
    try:
        import yaml
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except ImportError:
        logging.warning("PyYAML not installed, using default config")
        return get_default_config()
    except Exception as e:
        logging.error(f"Failed to load config: {str(e)}")
        return get_default_config()

def get_default_config() -> Dict[str, Any]:
    """获取默认配置"""
    return {
        'logging': {
            'level': 'INFO',
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
        'llm': {
            'provider': 'openai',
            'model': 'gpt-4-turbo',
            'temperature': 0.3,
            'max_tokens': 2000
        },
        'risk_analyzer': {
            'threshold': 60
        },
        'rule_engine': {
            'risk_weights': {
                'critical_clause_missing': 90,
                'unbalanced_terms': 80,
                'excessive_liability': 85,
                'unfair_termination': 75,
                'ambiguous_language': 60,
                'compliance_issue': 95
            }
        }
    }

def review_contract_from_file(file_path: str, contract_type: str = "general") -> Dict[str, Any]:
    """从文件审查合同"""
    try:
        # 读取文件内容
        file_processor = FileProcessor()
        contract_text = file_processor.read_file(file_path)
        
        if not contract_text:
            raise ValueError(f"无法读取文件内容: {file_path}")
        
        # 加载配置
        config = load_config()
        
        # 设置日志
        setup_logging(config.get('logging', {}))
        
        # 初始化审查Agent
        agent = ContractReviewAgent(config)
        
        # 执行审查
        result = agent.review_contract(contract_text, contract_type)
        
        return result
        
    except Exception as e:
        logging.error(f"合同审查失败: {str(e)}", exc_info=True)
        return {
            'error': str(e),
            'timestamp': datetime.now().isoformat(),
            'status': 'failed'
        }

def save_results(result: Dict[str, Any], output_path: str):
    """保存审查结果"""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        logging.info(f"审查结果已保存到: {output_path}")
    except Exception as e:
        logging.error(f"保存结果失败: {str(e)}", exc_info=True)

def print_summary(result: Dict[str, Any]):
    """打印审查摘要"""
    if 'error' in result:
        print(f"❌ 审查失败: {result['error']}")
        return
    
    assessment = result.get('overall_assessment', {})
    risk_level = assessment.get('risk_level', 'UNKNOWN')
    risk_score = assessment.get('risk_score', 0)
    summary = assessment.get('summary', '无摘要信息')
    
    # 使用颜色编码
    color_codes = {
        'LOW': '\033[92m',      # 绿色
        'MEDIUM': '\033[93m',   # 黄色
        'HIGH': '\033[91m',     # 红色
        'CRITICAL': '\033[91m', # 红色
        'UNKNOWN': '\033[90m'   # 灰色
    }
    
    reset_code = '\033[0m'
    color = color_codes.get(risk_level, reset_code)
    
    print(f"\n{color}=== 智能合同审查报告 ==={reset_code}")
    print(f"📋 风险等级: {color}{risk_level}{reset_code}")
    print(f"📊 风险评分: {color}{risk_score}/100{reset_code}")
    print(f"📝 摘要: {summary}")
    
    # 显示高风险条款数量
    risk_analysis = result.get('risk_analysis', {})
    high_risk_items = risk_analysis.get('high_risk_items', [])
    if high_risk_items:
        print(f"⚠️  高风险条款: {len(high_risk_items)}个")
    
    # 显示建议
    recommendations = result.get('recommendations', {})
    priority_actions = recommendations.get('priority_actions', [])
    if priority_actions:
        print("\n🎯 优先行动建议:")
        for action in priority_actions:
            print(f"   • {action}")
    
    consultation_advice = recommendations.get('consultation_advice', '')
    if consultation_advice:
        print(f"\n⚖️  法律咨询建议: {consultation_advice}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='智能合同审查Agent')
    parser.add_argument('file', help='合同文件路径')
    parser.add_argument('--type', default='general', help='合同类型 (commercial, employment, nda, etc.)')
    parser.add_argument('--output', help='输出文件路径 (JSON格式)')
    parser.add_argument('--verbose', action='store_true', help='详细输出模式')
    
    args = parser.parse_args()
    
    # 执行审查
    result = review_contract_from_file(args.file, args.type)
    
    # 打印摘要
    print_summary(result)
    
    # 保存结果
    if args.output:
        save_results(result, args.output)
        
        # 详细输出
        if args.verbose:
            print("\n\n=== 详细审查结果 ===")
            print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()