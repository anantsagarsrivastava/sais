export interface TopDiseasePrediction {
  label: string;
  display_name: string;
  confidence: number;
}

export interface DiseaseAdvisory {
  display_name: string;
  crop: string;
  pathogen_type: string;
  is_healthy: boolean;
  symptoms: string[];
  possible_causes: string[];
  prevention_methods: string[];
  management_recommendations: string[];
  disclaimer: string;
}

export interface DiseasePredictionResult {
  id: string;
  farm_id: string | null;
  image_url: string;
  predicted_label: string;
  display_name: string;
  confidence: number;
  low_confidence_warning: boolean;
  top_predictions: TopDiseasePrediction[];
  advisory: DiseaseAdvisory;
  model_version: string;
  created_at: string;
}

export interface DiseaseModelInfo {
  generated_at: string;
  architecture: string;
  model_version: string;
  dataset: {
    source: string;
    total_images: number;
    train_images: number;
    val_images: number;
    num_classes: number;
    classes: string[];
  };
  metrics: {
    val_accuracy: number;
    val_precision_macro: number;
    val_recall_macro: number;
    val_f1_macro: number;
    confusion_matrix: number[][];
  };
  epoch_history: Array<{
    epoch: number;
    train_loss: number;
    train_accuracy: number;
    val_accuracy: number;
  }>;
  dataset_limitations: string[];
}

export interface KnowledgeBaseResponse {
  disclaimer: string;
  entries: Array<DiseaseAdvisory & { label: string }>;
}
