import time
from enum import Enum

class TaskType(Enum):
    TEXT_GENERATION = "text_generation"
    QUESTION_ANSWERING = "question_answering"
    TEXT_SUMMARIZATION = "text_summarization"
    CONTENT_CREATION = "content_creation"
    LOGICAL_REASONING = "logical_reasoning"
    IMAGE_PROCESSING = "image_processing"
    SPEECH_RECOGNITION = "speech_recognition"

class ModelType(Enum):
    RAY_LLM = "ray_llm"
    RAY_VISION = "ray_vision"
    RAY_SPEECH = "ray_speech"
    RAY_MULTIMODAL = "ray_multimodal"

class ModelScheduler:
    def __init__(self):
        # 初始化模型调度器
        self.models = {
            ModelType.RAY_LLM: {
                "name": "Ray-LLM-v2.5",
                "capabilities": [
                    TaskType.TEXT_GENERATION,
                    TaskType.QUESTION_ANSWERING,
                    TaskType.TEXT_SUMMARIZATION,
                    TaskType.CONTENT_CREATION,
                    TaskType.LOGICAL_REASONING
                ],
                "status": "online",
                "performance": 0.95
            },
            ModelType.RAY_VISION: {
                "name": "Ray-Vision-v1.0",
                "capabilities": [TaskType.IMAGE_PROCESSING],
                "status": "online",
                "performance": 0.92
            },
            ModelType.RAY_SPEECH: {
                "name": "Ray-Speech-v1.0",
                "capabilities": [TaskType.SPEECH_RECOGNITION],
                "status": "online",
                "performance": 0.90
            },
            ModelType.RAY_MULTIMODAL: {
                "name": "Ray-Multimodal-v1.0",
                "capabilities": [
                    TaskType.TEXT_GENERATION,
                    TaskType.QUESTION_ANSWERING,
                    TaskType.IMAGE_PROCESSING
                ],
                "status": "online",
                "performance": 0.93
            }
        }
        
        # 任务类型到模型的映射
        self.task_model_mapping = {
            TaskType.TEXT_GENERATION: ModelType.RAY_LLM,
            TaskType.QUESTION_ANSWERING: ModelType.RAY_LLM,
            TaskType.TEXT_SUMMARIZATION: ModelType.RAY_LLM,
            TaskType.CONTENT_CREATION: ModelType.RAY_LLM,
            TaskType.LOGICAL_REASONING: ModelType.RAY_LLM,
            TaskType.IMAGE_PROCESSING: ModelType.RAY_VISION,
            TaskType.SPEECH_RECOGNITION: ModelType.RAY_SPEECH
        }
    
    def select_model(self, task_type, task_params=None):
        """根据任务类型选择最优模型"""
        try:
            print(f"[Scheduler] 选择模型: {task_type.value}")
            
            # 检查任务类型是否支持
            if task_type not in self.task_model_mapping:
                return {"error": f"不支持的任务类型: {task_type.value}"}
            
            # 获取推荐模型
            recommended_model = self.task_model_mapping[task_type]
            
            # 检查模型状态
            model_info = self.models.get(recommended_model)
            if not model_info or model_info["status"] != "online":
                # 寻找备选模型
                alternative_model = self._find_alternative_model(task_type)
                if not alternative_model:
                    return {"error": "没有可用的模型"}
                recommended_model = alternative_model
            
            # 模拟模型选择过程
            time.sleep(0.2)
            
            return {
                "model_type": recommended_model.value,
                "model_name": self.models[recommended_model]["name"],
                "capabilities": [cap.value for cap in self.models[recommended_model]["capabilities"]],
                "performance": self.models[recommended_model]["performance"]
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _find_alternative_model(self, task_type):
        """寻找备选模型"""
        for model_type, model_info in self.models.items():
            if (model_info["status"] == "online" and 
                task_type in model_info["capabilities"]):
                return model_type
        return None
    
    def dispatch_task(self, task_type, task_params):
        """调度任务到合适的模型"""
        try:
            # 选择模型
            model_selection = self.select_model(task_type, task_params)
            if "error" in model_selection:
                return model_selection
            
            # 模拟任务调度
            print(f"[Scheduler] 调度任务到模型: {model_selection['model_name']}")
            time.sleep(0.3)
            
            # 构建任务调度信息
            task_id = f"task_{int(time.time() * 1000)}"
            
            return {
                "task_id": task_id,
                "model_selection": model_selection,
                "task_type": task_type.value,
                "task_params": task_params,
                "dispatch_time": time.time()
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_model_status(self, model_type=None):
        """获取模型状态"""
        try:
            if model_type:
                return self.models.get(model_type, {"error": "模型不存在"})
            else:
                return {model_type.value: info for model_type, info in self.models.items()}
        except Exception as e:
            return {"error": str(e)}
    
    def update_model_status(self, model_type, status):
        """更新模型状态"""
        try:
            if model_type in self.models:
                self.models[model_type]["status"] = status
                return {"success": True, "message": f"模型 {model_type.value} 状态更新为 {status}"}
            else:
                return {"error": "模型不存在"}
        except Exception as e:
            return {"error": str(e)}

# 测试代码
if __name__ == "__main__":
    scheduler = ModelScheduler()
    
    # 测试模型选择
    result = scheduler.select_model(TaskType.TEXT_GENERATION)
    print("文本生成模型选择:", result)
    
    # 测试任务调度
    task_params = {"prompt": "写一篇关于人工智能的短文"}
    result = scheduler.dispatch_task(TaskType.TEXT_GENERATION, task_params)
    print("任务调度结果:", result)
    
    # 测试获取模型状态
    result = scheduler.get_model_status()
    print("所有模型状态:", result)
