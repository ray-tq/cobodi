# K · Hợp đồng bài tập | Designed

Mười fixture dưới đây chỉ kiểm tra cấu trúc và số học cho một hồ sơ hư cấu. Các dải số chưa được kiểm định sinh lý, không dùng để kê bài. Không có engine hoặc ghi COROS. Loại bài mở gồm phục hồi, easy, steady, endurance, progression, fartlek, tempo, ngưỡng, interval, repetition, strides, MP, HM, race, kiểm tra, leo dốc, kỹ thuật trail, đường dài, sức mạnh, core, bơi, cross-training, mobility và nghỉ.

## Thư viện mở theo Skill Registry và Knowledge Base

Road bổ sung medium-long, cruise intervals, hill sprints, hill repeats, race-specific intervals, fast-finish long runs, mô phỏng đua, đổi pace, time trials và assessment. Trail gồm easy, uphill intervals, leo liên tục, xuống dốc, hiking intervals, tích lũy độ cao, kỹ thuật, chạy dài và sức bền liên tiếp. Strength gồm tối đa, sức bền, đơn bên, eccentric, isometric, plyometrics, cân bằng và ổn định. Core phân biệt flexion, anti-extension, anti-rotation, ổn định bên và kiểm soát thân. Bơi có drill, aerobic, interval, phục hồi và sức bền. Trở lại tập, thích nghi nhiệt và can thiệp mới cần duyệt bằng chứng và điều kiện an toàn riêng.

## Quy ước

- Thứ tự mảng là sequence. Mỗi lá kết thúc theo giây hoặc mét. Nhóm có thể lồng nhau. Phục hồi giữa hiệp, giữa bài hoặc sau đoạn là lá có tên riêng. Drill và phần hỗ trợ tính đủ. Nhóm n lặp tính n lần các con và n−1 lần recovery, cộng thêm một recovery nếu after_last. Trường sets mô tả cùng nhóm, không nhân hai lần. Hoàn tất khi đạt tiêu chí và không vi phạm an toàn.
- fixed_s cộng mọi giây cố định, kể cả nghỉ. estimated_total_s cộng cả hai cận từng bước mét × giây/km ÷ 1000 hoặc mét × giây/100 m ÷ 100. Nếu chỉ có bước cố định hai cận bằng nhau. Tổng mét null khi có phần di chuyển chưa xác định cự ly. VO2 có 4800 m làm việc, tổng di chuyển chưa biết. Kiểm tra cận trên với slot sau khi trừ chuyển tiếp. Thiếu cận trên thì cần làm rõ. Không cắt khởi động, nghỉ hoặc thả lỏng. Threshold cần 65 phút, không vừa slot 60 phút. Easy + Strides tính 45 phút easy gồm khởi động, bốn lần nghỉ và thêm 10 phút thả lỏng.
- Primary điều khiển thực hiện. Dải khác là giám sát. Các bước kế thừa preconditions, stop, adjust và complete của bài, có thể siết chặt. Phần mở rộng nullable theo môn gồm speed_m_s, hr_zone, power_w, power_zone, cadence_spm, gain_m, recovery_hr_condition, technique, completion, secondary, RIR, rest_between_exercises_s và đơn vị tải. Không có tải dự kiến nếu chưa xác thực. Mỗi bên tính riêng. Strength dùng số lần × tổng giây pha xuống và lên, Core dùng tổng lượt × thời gian giữ. Khi không biết thời gian chuyển bên phải thêm bước trước phê duyệt. Pool tính trọn chiều dài. MP và Long cần kế hoạch tiếp nước và năng lượng cá nhân đã xác minh trước thực hiện.
- Canonical độc lập nhà cung cấp. Adapter tương lai đối chiếu từng loại, độ sâu nhóm, nghỉ cuối, đơn vị, đích kép, phase và exercise ID với capability có phiên bản. Hiện chưa xác thực khả năng xuất. Chặn cấu trúc không biểu diễn được, ID thiếu hoặc tổ hợp mất nghĩa, hiển thị diff trước khi xin quyền ghi và xác nhận riêng. Quyền đọc không đủ.

## JSON Schema 2020-12 cho một bài

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "properties": {
    "name": {
      "type": "string",
      "minLength": 1
    },
    "sport": {
      "enum": [
        "road",
        "trail",
        "strength",
        "core",
        "swim",
        "cycling",
        "walking",
        "hiking",
        "trekking",
        "cardio",
        "yoga",
        "other"
      ]
    },
    "phase": {
      "type": "string",
      "minLength": 1
    },
    "objective": {
      "type": "string",
      "minLength": 1
    },
    "priority": {
      "type": "string",
      "minLength": 1
    },
    "stimulus": {
      "type": "string",
      "minLength": 1
    },
    "profile": {
      "type": "string",
      "minLength": 1
    },
    "equipment": {
      "type": "string",
      "minLength": 1
    },
    "environment": {
      "type": "string",
      "minLength": 1
    },
    "preconditions": {
      "type": "string",
      "minLength": 1
    },
    "stop": {
      "type": "string",
      "minLength": 1
    },
    "complete": {
      "type": "string",
      "minLength": 1
    },
    "adjust": {
      "type": "string",
      "minLength": 1
    },
    "primary": {
      "type": "string",
      "minLength": 1
    },
    "steps": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/node"
      },
      "minItems": 1
    },
    "fixed_s": {
      "type": "number",
      "minimum": 0
    },
    "estimated_total_s": {
      "type": "array",
      "items": {
        "type": "number",
        "minimum": 0
      },
      "minItems": 2,
      "maxItems": 2
    },
    "distance_m": {
      "type": [
        "number",
        "null"
      ]
    },
    "load": {
      "type": [
        "number",
        "null"
      ]
    },
    "pool_m": {
      "type": "integer",
      "minimum": 1
    },
    "type": {
      "type": "string"
    },
    "version": {
      "const": "1.0"
    }
  },
  "required": [
    "name",
    "sport",
    "phase",
    "objective",
    "priority",
    "stimulus",
    "profile",
    "equipment",
    "environment",
    "preconditions",
    "stop",
    "complete",
    "adjust",
    "primary",
    "steps",
    "fixed_s",
    "estimated_total_s",
    "distance_m",
    "load",
    "type",
    "version"
  ],
  "$defs": {
    "node": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "repeat": {
              "type": "integer",
              "minimum": 1,
              "maximum": 100
            },
            "steps": {
              "type": "array",
              "items": {
                "$ref": "#/$defs/node"
              },
              "minItems": 1
            },
            "after_last": {
              "type": "boolean"
            },
            "recovery": {
              "allOf": [
                {
                  "$ref": "#/$defs/node"
                },
                {
                  "required": [
                    "kind"
                  ],
                  "properties": {
                    "kind": {
                      "const": "recovery"
                    }
                  }
                }
              ]
            }
          },
          "required": [
            "repeat",
            "steps",
            "after_last",
            "recovery"
          ]
        },
        {
          "type": "object",
          "properties": {
            "name": {
              "type": "string",
              "minLength": 1
            },
            "kind": {
              "enum": [
                "warm",
                "drill",
                "work",
                "support",
                "recovery",
                "cool"
              ]
            },
            "primary": {
              "type": "string",
              "minLength": 1
            },
            "rpe": {
              "type": "array",
              "items": {
                "type": "number",
                "minimum": 0,
                "maximum": 10
              },
              "minItems": 2,
              "maxItems": 2
            },
            "hr_bpm": {
              "type": "array",
              "items": {
                "type": "number",
                "minimum": 0
              },
              "minItems": 2,
              "maxItems": 2
            },
            "seconds": {
              "type": "number",
              "exclusiveMinimum": 0
            },
            "meters": {
              "type": "number",
              "exclusiveMinimum": 0
            },
            "pace_s_km": {
              "type": "array",
              "items": {
                "type": "number",
                "minimum": 0
              },
              "minItems": 2,
              "maxItems": 2
            },
            "pace_s_100m": {
              "type": "array",
              "items": {
                "type": "number",
                "minimum": 0
              },
              "minItems": 2,
              "maxItems": 2
            },
            "exercise": {
              "type": "object",
              "properties": {
                "provider_id": {
                  "type": [
                    "string",
                    "null"
                  ]
                },
                "sets": {
                  "type": "integer",
                  "minimum": 1
                },
                "reps": {
                  "type": "number",
                  "minimum": 0
                },
                "per_side": {
                  "type": "number",
                  "minimum": 0
                },
                "hold_s": {
                  "type": "number",
                  "minimum": 0
                },
                "eccentric_s": {
                  "type": "number",
                  "minimum": 0
                },
                "concentric_s": {
                  "type": "number",
                  "minimum": 0
                },
                "kg": {
                  "type": "number",
                  "minimum": 0
                },
                "bodyweight": {
                  "type": "boolean"
                },
                "technique": {
                  "type": "string",
                  "minLength": 1
                },
                "substitute": {
                  "type": "string",
                  "minLength": 1
                }
              },
              "required": [
                "provider_id",
                "sets",
                "reps",
                "per_side",
                "hold_s",
                "eccentric_s",
                "concentric_s",
                "kg",
                "bodyweight",
                "technique",
                "substitute"
              ]
            },
            "stroke": {
              "type": "string",
              "minLength": 1
            },
            "terrain": {
              "type": "string",
              "minLength": 1
            },
            "grade_pct": {
              "type": "array",
              "items": {
                "type": "number",
                "minimum": 0
              },
              "minItems": 2,
              "maxItems": 2
            }
          },
          "required": [
            "name",
            "kind",
            "primary",
            "rpe"
          ],
          "oneOf": [
            {
              "required": [
                "seconds"
              ]
            },
            {
              "required": [
                "meters",
                "pace_s_km"
              ]
            },
            {
              "required": [
                "meters",
                "pace_s_100m"
              ]
            }
          ]
        }
      ]
    }
  }
}
```

## Bộ ví dụ JSON

```json
[
{"name": "Easy + Strides", "sport": "road", "phase": "development", "objective": "relaxed coordination", "priority": "support", "stimulus": "relaxed coordination", "profile": "fixture-A/v1", "equipment": "shoes", "environment": "flat, mild", "preconditions": "safety clearance, current profile, full slot", "stop": "pain, symptoms or unsafe conditions", "complete": "all work and transitions within technique and safety limits", "adjust": "reduce effort if form or conditions deteriorate, stop if unresolved", "primary": "technique", "steps": [{"name": "Easy", "seconds": 2700, "rpe": [2, 3], "primary": "RPE", "kind": "warm", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}, {"repeat": 5, "steps": [{"name": "Relaxed strides", "seconds": 20, "rpe": [4, 5], "primary": "technique", "kind": "work"}], "recovery": {"name": "Rest", "seconds": 60, "rpe": [0, 1], "primary": "seconds", "kind": "recovery"}, "after_last": false}, {"name": "Easy", "seconds": 600, "rpe": [2, 3], "primary": "RPE", "kind": "cool", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}], "fixed_s": 3640, "estimated_total_s": [3640, 3640], "distance_m": null, "load": null, "type": "Easy + Strides", "version": "1.0"},
{"name": "Continuous Tempo", "sport": "road", "phase": "development", "objective": "continuous controlled effort", "priority": "support", "stimulus": "continuous controlled effort", "profile": "fixture-A/v1", "equipment": "shoes", "environment": "flat, mild", "preconditions": "safety clearance, current profile, full slot", "stop": "pain, symptoms or unsafe conditions", "complete": "all work and transitions within technique and safety limits", "adjust": "reduce effort if form or conditions deteriorate, stop if unresolved", "primary": "pace", "steps": [{"name": "Easy", "seconds": 900, "rpe": [2, 3], "primary": "RPE", "kind": "warm", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}, {"name": "Tempo", "seconds": 1200, "rpe": [5, 6], "primary": "pace", "kind": "work", "pace_s_km": [290, 305], "hr_bpm": [145, 155]}, {"name": "Easy", "seconds": 600, "rpe": [2, 3], "primary": "RPE", "kind": "cool", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}], "fixed_s": 2700, "estimated_total_s": [2700, 2700], "distance_m": null, "load": null, "type": "Continuous Tempo", "version": "1.0"},
{"name": "Threshold Intervals", "sport": "road", "phase": "development", "objective": "sustain controlled threshold", "priority": "support", "stimulus": "sustain controlled threshold", "profile": "fixture-A/v1", "equipment": "shoes", "environment": "flat, mild", "preconditions": "safety clearance, current profile, full slot", "stop": "pain, symptoms or unsafe conditions", "complete": "all work and transitions within technique and safety limits", "adjust": "reduce effort if form or conditions deteriorate, stop if unresolved", "primary": "pace", "steps": [{"name": "Easy", "seconds": 900, "rpe": [2, 3], "primary": "RPE", "kind": "warm", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}, {"repeat": 4, "steps": [{"name": "Threshold", "seconds": 480, "rpe": [6, 7], "primary": "pace", "kind": "work", "pace_s_km": [280, 290], "hr_bpm": [155, 165]}], "recovery": {"name": "Easy jog", "seconds": 120, "rpe": [1, 2], "primary": "RPE", "kind": "recovery"}, "after_last": true}, {"name": "Easy", "seconds": 600, "rpe": [2, 3], "primary": "RPE", "kind": "cool", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}], "fixed_s": 3900, "estimated_total_s": [3900, 3900], "distance_m": null, "load": null, "type": "Threshold Intervals", "version": "1.0"},
{"name": "VO2 Max Intervals", "sport": "road", "phase": "development", "objective": "consistent repeats, observe delayed HR", "priority": "support", "stimulus": "consistent repeats, observe delayed HR", "profile": "fixture-A/v1", "equipment": "shoes", "environment": "flat, mild", "preconditions": "safety clearance, current profile, full slot", "stop": "pain, symptoms or unsafe conditions", "complete": "all work and transitions within technique and safety limits", "adjust": "reduce effort if form or conditions deteriorate, stop if unresolved", "primary": "pace", "steps": [{"name": "Easy", "seconds": 900, "rpe": [2, 3], "primary": "RPE", "kind": "warm", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}, {"repeat": 6, "steps": [{"name": "Interval", "kind": "work", "meters": 800, "pace_s_km": [250, 260], "primary": "pace", "rpe": [7, 8], "hr_bpm": [145, 165]}], "recovery": {"name": "Easy jog", "seconds": 120, "rpe": [1, 2], "primary": "RPE", "kind": "recovery"}, "after_last": false}, {"name": "Easy", "seconds": 600, "rpe": [2, 3], "primary": "RPE", "kind": "cool", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}], "fixed_s": 2100, "estimated_total_s": [3300, 3348], "distance_m": null, "load": null, "type": "VO2 Max Intervals", "version": "1.0"},
{"name": "Marathon Pace", "sport": "road", "phase": "development", "objective": "race specificity and rehearsed fueling", "priority": "support", "stimulus": "race specificity and rehearsed fueling", "profile": "fixture-A/v1", "equipment": "shoes", "environment": "flat, mild", "preconditions": "safety clearance, current profile, full slot", "stop": "pain, symptoms or unsafe conditions", "complete": "all work and transitions within technique and safety limits", "adjust": "reduce effort if form or conditions deteriorate, stop if unresolved", "primary": "pace", "steps": [{"name": "Easy", "kind": "warm", "meters": 2000, "pace_s_km": [350, 390], "primary": "pace", "rpe": [2, 3], "hr_bpm": [120, 140]}, {"repeat": 3, "steps": [{"name": "Current MP", "kind": "work", "meters": 4000, "pace_s_km": [300, 310], "primary": "pace", "rpe": [5, 6], "hr_bpm": [145, 165]}], "recovery": {"name": "Easy", "kind": "recovery", "meters": 1000, "pace_s_km": [350, 390], "primary": "pace", "rpe": [2, 3], "hr_bpm": [120, 140]}, "after_last": true}, {"name": "Easy", "kind": "cool", "meters": 2000, "pace_s_km": [350, 390], "primary": "pace", "rpe": [2, 3], "hr_bpm": [120, 140]}], "fixed_s": 0, "estimated_total_s": [6050, 6450], "distance_m": 19000, "load": null, "type": "Marathon Pace", "version": "1.0"},
{"name": "Long Run", "sport": "road", "phase": "development", "objective": "durability with verified hydration and fueling plan", "priority": "support", "stimulus": "durability with verified hydration and fueling plan", "profile": "fixture-A/v1", "equipment": "shoes", "environment": "flat, mild", "preconditions": "safety clearance, current profile, full slot", "stop": "pain, symptoms or unsafe conditions", "complete": "all work and transitions within technique and safety limits", "adjust": "reduce effort if form or conditions deteriorate, stop if unresolved", "primary": "RPE", "steps": [{"name": "Easy", "seconds": 900, "rpe": [2, 3], "primary": "RPE", "kind": "warm", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}, {"name": "Easy", "seconds": 4200, "rpe": [2, 3], "primary": "RPE", "kind": "work", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}, {"name": "Easy", "seconds": 600, "rpe": [2, 3], "primary": "RPE", "kind": "cool", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}], "fixed_s": 5700, "estimated_total_s": [5700, 5700], "distance_m": null, "load": null, "type": "Long Run", "version": "1.0"},
{"name": "Trail hill workout", "sport": "trail", "phase": "development", "objective": "uphill control", "priority": "support", "stimulus": "uphill control", "profile": "fixture-A/v1", "equipment": "shoes", "environment": "surveyed trail, safe descent", "preconditions": "safety clearance, current profile, full slot", "stop": "pain, symptoms or unsafe conditions", "complete": "all work and transitions within technique and safety limits", "adjust": "reduce effort if form or conditions deteriorate, stop if unresolved", "primary": "RPE", "steps": [{"name": "Easy", "seconds": 900, "rpe": [2, 3], "primary": "RPE", "kind": "warm", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}, {"repeat": 4, "steps": [{"name": "Hill", "seconds": 180, "rpe": [5, 6], "primary": "RPE", "kind": "work", "terrain": "stable climb", "grade_pct": [3, 5]}], "recovery": {"name": "Walk down", "seconds": 180, "rpe": [1, 2], "primary": "RPE", "kind": "recovery"}, "after_last": true}, {"name": "Easy", "seconds": 600, "rpe": [2, 3], "primary": "RPE", "kind": "cool", "hr_bpm": [120, 140], "pace_s_km": [350, 390]}], "fixed_s": 2940, "estimated_total_s": [2940, 2940], "distance_m": null, "load": null, "type": "Trail hill workout", "version": "1.0"},
{"name": "Strength", "sport": "strength", "phase": "development", "objective": "controlled movement", "priority": "support", "stimulus": "controlled movement", "profile": "fixture-A/v1", "equipment": "box", "environment": "studio", "preconditions": "safety clearance, current profile, full slot", "stop": "pain, symptoms or unsafe conditions", "complete": "all work and transitions within technique and safety limits", "adjust": "reduce effort if form or conditions deteriorate, stop if unresolved", "primary": "technique", "steps": [{"name": "Mobility", "seconds": 300, "rpe": [1, 2], "primary": "technique", "kind": "warm"}, {"repeat": 3, "steps": [{"name": "Box squat", "seconds": 32, "rpe": [3, 4], "primary": "technique", "kind": "work", "exercise": {"provider_id": null, "sets": 3, "reps": 8, "per_side": 0, "hold_s": 0, "eccentric_s": 3, "concentric_s": 1, "kg": 0, "bodyweight": true, "technique": "controlled descent", "substitute": "chair rise"}}], "recovery": {"name": "Rest", "seconds": 60, "rpe": [0, 1], "primary": "seconds", "kind": "recovery"}, "after_last": false}, {"name": "Relax", "seconds": 300, "rpe": [1, 2], "primary": "RPE", "kind": "cool"}], "fixed_s": 816, "estimated_total_s": [816, 816], "distance_m": null, "load": null, "type": "Strength", "version": "1.0"},
{"name": "Core", "sport": "core", "phase": "development", "objective": "trunk stability", "priority": "support", "stimulus": "trunk stability", "profile": "fixture-A/v1", "equipment": "mat", "environment": "studio", "preconditions": "safety clearance, current profile, full slot", "stop": "pain, symptoms or unsafe conditions", "complete": "all work and transitions within technique and safety limits", "adjust": "reduce effort if form or conditions deteriorate, stop if unresolved", "primary": "technique", "steps": [{"name": "Mobility", "seconds": 300, "rpe": [1, 2], "primary": "technique", "kind": "warm"}, {"repeat": 3, "steps": [{"name": "Side plank", "seconds": 40, "rpe": [3, 4], "primary": "technique", "kind": "work", "exercise": {"provider_id": null, "sets": 3, "reps": 2, "per_side": 1, "hold_s": 20, "eccentric_s": 0, "concentric_s": 0, "kg": 0, "bodyweight": true, "technique": "stable trunk", "substitute": "supported brace"}}], "recovery": {"name": "Rest", "seconds": 60, "rpe": [0, 1], "primary": "seconds", "kind": "recovery"}, "after_last": false}, {"name": "Relax", "seconds": 300, "rpe": [1, 2], "primary": "RPE", "kind": "cool"}], "fixed_s": 840, "estimated_total_s": [840, 840], "distance_m": null, "load": null, "type": "Core", "version": "1.0"},
{"name": "Swimming", "sport": "swim", "phase": "development", "objective": "stroke control", "priority": "support", "stimulus": "stroke control", "profile": "fixture-A/v1", "equipment": "pool", "environment": "supervised pool", "preconditions": "safety clearance, current profile, full slot", "stop": "pain, symptoms or unsafe conditions", "complete": "all work and transitions within technique and safety limits", "adjust": "reduce effort if form or conditions deteriorate, stop if unresolved", "primary": "pace_s_100m", "steps": [{"name": "Easy", "meters": 200, "kind": "warm", "stroke": "freestyle", "primary": "pace_s_100m", "pace_s_100m": [110, 130], "rpe": [3, 4]}, {"name": "Drill", "meters": 100, "kind": "drill", "stroke": "freestyle", "primary": "pace_s_100m", "pace_s_100m": [110, 130], "rpe": [3, 4]}, {"repeat": 4, "steps": [{"name": "Steady", "meters": 100, "kind": "work", "stroke": "freestyle", "primary": "pace_s_100m", "pace_s_100m": [110, 130], "rpe": [3, 4]}], "recovery": {"name": "Wall rest", "seconds": 30, "rpe": [0, 1], "primary": "seconds", "kind": "recovery"}, "after_last": false}, {"name": "Easy", "meters": 100, "kind": "cool", "stroke": "freestyle", "primary": "pace_s_100m", "pace_s_100m": [110, 130], "rpe": [3, 4]}], "fixed_s": 90, "estimated_total_s": [970, 1130], "distance_m": 800, "load": null, "pool_m": 25, "type": "Swimming", "version": "1.0"}
]
```
