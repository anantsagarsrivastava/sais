export interface CropPredictionPayload {
  farm_id?: string | null;
  nitrogen?: number | null;
  phosphorus?: number | null;
  potassium?: number | null;
  temperature?: number | null;
  humidity?: number | null;
  soil_ph?: number | null;
  rainfall?: number | null;
}

export interface AlternativeCrop {
  crop: string;
  probability: number;
}

export interface ShapFeature {
  feature: string;
  display_name: string;
  value: number;
  shap_value: number;
  impact: 'positive' | 'negative' | string;
}

export interface CropPredictionResult {
  id: string;
  farm_id: string | null;
  input_features: Record<string, number>;
  recommended_crop: string;
  confidence: number;
  alternatives: AlternativeCrop[];
  shap_explanation: ShapFeature[];
  model_name: string;
  model_version: string;
  out_of_range_warnings: string[];
  created_at: string;
}

export interface ModelComparisonRow {
  model_name: string;
  accuracy: number;
  precision_macro: number;
  recall_macro: number;
  f1_macro: number;
  f1_weighted: number;
  confusion_matrix: number[][];
}

export interface CropModelInfo {
  generated_at: string;
  dataset: {
    file: string;
    total_rows: number;
    train_rows: number;
    test_rows: number;
    num_classes: number;
    classes: string[];
    missing_values: Record<string, number>;
    duplicate_rows: number;
    feature_bounds: Record<string, { min: number; max: number; mean: number; std: number }>;
  };
  feature_engineering_experiment: {
    cv_folds: number;
    base_7_features_rf_f1_macro: number;
    engineered_11_features_rf_f1_macro: number;
    note: string;
  };
  model_comparisons: ModelComparisonRow[];
  selected_model: {
    model_name: string;
    model_version: string;
    test_accuracy: number;
    test_precision_macro: number;
    test_recall_macro: number;
    test_f1_macro: number;
    confusion_matrix: number[][];
  };
  dataset_limitations: string[];
}
