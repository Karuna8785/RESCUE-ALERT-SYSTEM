export interface User {
  id: number;
  email: string;
  full_name: string;
  phone: string;
  role_name: 'admin' | 'responder' | 'user' | string;
  is_active: boolean;
  location_privacy_mode: 'exact' | 'approximate' | 'masked' | string;
  preferred_countdown_seconds: number;
  browser_notifications_enabled: boolean;
  auto_escalate_enabled: boolean;
  medical_notes: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface EmergencyContact {
  id: number;
  user_id: number;
  name: string;
  relationship_label: string;
  phone: string;
  email: string;
  priority_order: number;
  is_active: boolean;
  notify_on_fall: boolean;
  notify_on_accident: boolean;
  notify_on_abnormal: boolean;
  created_at: string;
}

export interface SensorReading {
  id: number;
  user_id: number;
  device_id: string;
  source: string;
  accel_x: number;
  accel_y: number;
  accel_z: number;
  gyro_x: number;
  gyro_y: number;
  gyro_z: number;
  heart_rate_bpm: number | null;
  spo2_percent: number | null;
  accel_magnitude: number;
  gyro_magnitude: number;
  scenario_hint: string | null;
  recorded_at: string;
}

export interface AIPrediction {
  predicted_label: string;
  is_emergency: boolean;
  confidence_score: number;
  severity: string;
  false_positive_risk: boolean;
  probabilities: Record<string, number>;
  accel_magnitude: number;
  gyro_magnitude: number;
  model_version: string;
  reading: SensorReading | null;
  triggered_event_id: number | null;
}

export interface AIModelVersion {
  id: number;
  version_tag: string;
  algorithm: string;
  accuracy: number;
  f1_score: number;
  precision_score: number;
  recall_score: number;
  training_samples: number;
  feature_names: string;
  is_active: boolean;
  trained_at: string;
}

export interface LocationItem {
  id: number;
  user_id: number;
  emergency_event_id: number | null;
  latitude: number;
  longitude: number;
  accuracy_meters: number;
  speed_kmh: number | null;
  source: string;
  address_label: string;
  osm_url: string;
  privacy_applied: string;
  recorded_at: string;
}

export interface NotificationItem {
  id: number;
  emergency_event_id: number;
  contact_id: number | null;
  user_id: number;
  channel: string;
  recipient_label: string;
  title: string;
  message: string;
  map_link: string;
  status: string;
  created_at: string;
}

export interface AlertHistoryItem {
  id: number;
  emergency_event_id: number;
  previous_status: string | null;
  new_status: string;
  actor_user_id: number | null;
  action: string;
  details: string;
  created_at: string;
}

export interface EmergencyEvent {
  id: number;
  user_id: number;
  user_name: string;
  user_email: string;
  event_type: string;
  severity: string;
  status: string;
  confidence_score: number;
  is_false_positive: boolean;
  verification_deadline: string | null;
  verified_at: string | null;
  cancelled_reason: string | null;
  resolved_at: string | null;
  notes: string;
  created_at: string;
  updated_at: string;
  latest_location: LocationItem | null;
  notifications: NotificationItem[];
  history: AlertHistoryItem[];
}

export interface DashboardSummary {
  total_emergencies: number;
  active_emergencies: number;
  resolved_emergencies: number;
  cancelled_emergencies: number;
  fall_detection_count: number;
  accident_detection_count: number;
  abnormal_movement_count: number;
  recent_alerts: EmergencyEvent[];
  latest_location: LocationItem | null;
  daily_trend: Array<{ date: string; falls: number; accidents: number; abnormal: number }>;
  category_breakdown: Array<{ name: string; value: number }>;
  active_model_version: string;
}

export interface AdminAnalytics {
  total_users: number;
  active_users: number;
  total_contacts: number;
  total_sensor_readings: number;
  total_emergencies: number;
  active_emergencies: number;
  false_alarm_rate: number;
  total_notifications_sent: number;
  events_by_type: Array<{ name: string; value: number }>;
  events_by_status: Array<{ name: string; value: number }>;
  model_accuracy: number;
  model_version: string;
}

export interface RoleSummary {
  id: number;
  name: string;
  description: string;
  permissions: string[];
}

export interface AuditLogItem {
  id: number;
  user_id: number | null;
  user_email: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  ip_address: string;
  status_code: number;
  details: string;
  created_at: string;
}
