db = db.getSiblingDB("fraud_elt");

db.createCollection("alerts", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["alert_id", "entity_type", "entity_id", "risk_score", "status", "created_at"],
      properties: {
        alert_id: { bsonType: "string" },
        entity_type: { enum: ["account", "user", "ip", "device"] },
        entity_id: { bsonType: "string" },
        scenario: { bsonType: ["string", "null"] },
        risk_score: { bsonType: "double", minimum: 0, maximum: 1 },
        status: { enum: ["OPEN", "INVESTIGATING", "RESOLVED_FRAUD", "FALSE_POSITIVE"] },
        signals: { bsonType: "object" },
        ground_truth_fraud: { bsonType: ["bool", "null"] },
        created_at: { bsonType: "date" },
        updated_at: { bsonType: "date" }
      }
    }
  }
});

db.createCollection("rules");
db.createCollection("risk_profiles");

db.alerts.createIndex({ alert_id: 1 }, { unique: true });
db.alerts.createIndex({ status: 1, created_at: -1 });
db.alerts.createIndex({ entity_type: 1, entity_id: 1, created_at: -1 });
db.alerts.createIndex({ risk_score: -1 });

db.rules.createIndex({ rule_id: 1 }, { unique: true });
db.rules.createIndex({ enabled: 1 });

db.risk_profiles.createIndex({ entity_type: 1, entity_id: 1 }, { unique: true });