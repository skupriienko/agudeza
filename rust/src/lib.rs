#![forbid(unsafe_code)]

use std::cmp::Ordering;
use std::collections::{BTreeMap, BTreeSet};

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn new(src: &'a str) -> Self {
            Self {
                bytes: src.as_bytes(),
                pos: 0,
            }
        }

        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&mut self) -> Option<u8> {
            self.skip_ws();
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                Some(ch) => Err(format!("Unexpected byte '{}' at {}", ch as char, self.pos)),
                None => Err("Unexpected end of JSON input".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null literal".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid boolean literal".to_string())
            }
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.bytes.get(self.pos) != Some(&b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                if b == b'"' {
                    self.pos += 1;
                    return Ok(out);
                }
                if b == b'\\' {
                    self.pos += 1;
                    let esc = *self
                        .bytes
                        .get(self.pos)
                        .ok_or_else(|| "Unterminated escape".to_string())?;
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\u{0008}'),
                        b'f' => out.push('\u{000C}'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            if self.pos + 4 > self.bytes.len() {
                                return Err("Invalid \\u escape".to_string());
                            }
                            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                                .map_err(|_| "Invalid UTF-8 in \\u escape".to_string())?;
                            let code = u32::from_str_radix(hex, 16)
                                .map_err(|_| "Invalid hex in \\u escape".to_string())?;
                            self.pos += 4;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.pos + 6 <= self.bytes.len()
                                    && &self.bytes[self.pos..self.pos + 2] == b"\\u"
                                {
                                    let low_hex = std::str::from_utf8(
                                        &self.bytes[self.pos + 2..self.pos + 6],
                                    )
                                    .map_err(|_| "Invalid UTF-8 in surrogate".to_string())?;
                                    let low = u32::from_str_radix(low_hex, 16)
                                        .map_err(|_| "Invalid hex in surrogate".to_string())?;
                                    if (0xDC00..=0xDFFF).contains(&low) {
                                        self.pos += 6;
                                        let combined =
                                            0x10000 + (((code - 0xD800) << 10) | (low - 0xDC00));
                                        let ch = char::from_u32(combined)
                                            .ok_or_else(|| "Invalid surrogate pair".to_string())?;
                                        out.push(ch);
                                        continue;
                                    }
                                }
                                return Err("Unpaired high surrogate".to_string());
                            }
                            let ch = char::from_u32(code)
                                .ok_or_else(|| "Invalid codepoint".to_string())?;
                            out.push(ch);
                        }
                        other => return Err(format!("Invalid escape \\{}", other as char)),
                    }
                } else {
                    let rest = std::str::from_utf8(&self.bytes[self.pos..])
                        .map_err(|_| "Invalid UTF-8 in string".to_string())?;
                    let ch = rest.chars().next().ok_or_else(|| "EOF".to_string())?;
                    out.push(ch);
                    self.pos += ch.len_utf8();
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.bytes.get(self.pos) == Some(&b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                self.pos += 1;
            }
            if self.bytes.get(self.pos) == Some(&b'.') {
                is_float = true;
                self.pos += 1;
                while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                    self.pos += 1;
                }
            }
            if matches!(self.bytes.get(self.pos), Some(b'e') | Some(b'E')) {
                is_float = true;
                self.pos += 1;
                if matches!(self.bytes.get(self.pos), Some(b'+') | Some(b'-')) {
                    self.pos += 1;
                }
                while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                    self.pos += 1;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos])
                .map_err(|_| "Invalid UTF-8 in number".to_string())?;
            if is_float {
                let f: f64 = s.parse().map_err(|_| format!("Invalid float: {s}"))?;
                Ok(JsonValue::Float(f))
            } else if let Ok(i) = s.parse::<i64>() {
                Ok(JsonValue::Int(i))
            } else {
                let f: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
                Ok(JsonValue::Float(f))
            }
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']' in array".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                if self.peek() != Some(b'"') {
                    return Err("Expected string key in object".to_string());
                }
                let key = self.parse_string()?;
                if self.peek() != Some(b':') {
                    return Err("Expected ':' after object key".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}' in object".to_string()),
                }
            }
        }
    }

    pub fn parse_json(src: &str) -> Result<JsonValue, String> {
        let mut p = Parser::new(src);
        let val = p.parse_value()?;
        p.skip_ws();
        if p.pos != p.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }
}

fn round4(v: f64) -> f64 {
    (v * 10000.0).round() / 10000.0
}

fn obj(pairs: Vec<(&str, JsonValue)>) -> JsonValue {
    let mut m = BTreeMap::new();
    for (k, v) in pairs {
        m.insert(k.to_string(), v);
    }
    JsonValue::Object(m)
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    obj(vec![("ok", JsonValue::Bool(true)), ("result", result)])
}

pub fn err_response(msg: &str) -> JsonValue {
    obj(vec![
        ("ok", JsonValue::Bool(false)),
        ("error", JsonValue::Str(msg.to_string())),
    ])
}

struct BuiltinMech {
    domain: &'static str,
    name: &'static str,
    invariants: &'static [&'static str],
    mechanism: &'static str,
}

const BUILTIN_CATALOG: &[BuiltinMech] = &[
    BuiltinMech {
        domain: "biology",
        name: "Thymic Negative Selection",
        invariants: &["anomaly_detection", "self_baseline", "isolation", "zero_signatures"],
        mechanism: "Eliminate T-cells that react to Self; pass only Non-Self structural deviations.",
    },
    BuiltinMech {
        domain: "biology",
        name: "Myelin Synaptic Pruning",
        invariants: &["feedback_loop", "decay", "pruning", "graph_traversal"],
        mechanism: "Strengthen repeatedly traversed pathways and prune unused connections.",
    },
    BuiltinMech {
        domain: "physics",
        name: "Thermodynamic Hysteresis Buffer",
        invariants: &["threshold_trigger", "cooldown", "stability", "oscillation_damping"],
        mechanism: "Separate activation and recovery thresholds to prevent rapid state flapping.",
    },
    BuiltinMech {
        domain: "physics",
        name: "Roche Tidal Limit",
        invariants: &["coupling_overhead", "scale_collapse", "coordination_cost", "team_size"],
        mechanism: "Exceeding critical coupling radius tears coherent structure apart.",
    },
    BuiltinMech {
        domain: "jurisprudence",
        name: "Collateral Estoppel",
        invariants: &["precedent_conflict", "immutability", "audit_trail", "consistency"],
        mechanism: "Prevent re-litigating settled invariants against historical ledger.",
    },
    BuiltinMech {
        domain: "jurisprudence",
        name: "Strict Liability Firewall",
        invariants: &["blast_radius", "isolation", "gate", "deterministic_veto"],
        mechanism: "Enforce hard boundary invariants regardless of caller intent.",
    },
];

pub fn collide_bisociation_frames(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let prob_invs: BTreeSet<String> = payload
        .get("problem_invariants")
        .and_then(JsonValue::as_array)
        .map(|arr| {
            arr.iter()
                .filter_map(JsonValue::as_str)
                .map(|s| s.trim().to_lowercase())
                .filter(|s| !s.is_empty())
                .collect()
        })
        .unwrap_or_default();

    struct MechItem {
        domain: String,
        name: String,
        invariants: BTreeSet<String>,
        mechanism: String,
    }

    let mut catalog: Vec<MechItem> = Vec::new();
    if let Some(custom) = payload.get("mechanism_catalog").and_then(JsonValue::as_array) {
        if !custom.is_empty() {
            for item in custom {
                let Some(m) = item.as_object() else {
                    continue;
                };
                let domain = m
                    .get("domain")
                    .and_then(JsonValue::as_str)
                    .unwrap_or("general")
                    .trim()
                    .to_lowercase();
                let name = m
                    .get("name")
                    .and_then(JsonValue::as_str)
                    .unwrap_or("unnamed")
                    .trim()
                    .to_string();
                let mechanism = m
                    .get("mechanism")
                    .and_then(JsonValue::as_str)
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let invs: BTreeSet<String> = m
                    .get("invariants")
                    .and_then(JsonValue::as_array)
                    .map(|arr| {
                        arr.iter()
                            .filter_map(JsonValue::as_str)
                            .map(|s| s.trim().to_lowercase())
                            .filter(|s| !s.is_empty())
                            .collect()
                    })
                    .unwrap_or_default();
                catalog.push(MechItem {
                    domain,
                    name,
                    invariants: invs,
                    mechanism,
                });
            }
        }
    }
    if catalog.is_empty() {
        for b in BUILTIN_CATALOG {
            catalog.push(MechItem {
                domain: b.domain.to_string(),
                name: b.name.to_string(),
                invariants: b.invariants.iter().map(|s| (*s).to_string()).collect(),
                mechanism: b.mechanism.to_string(),
            });
        }
    }

    let mut scored: Vec<(f64, String, String, Vec<String>, String)> = Vec::new();
    for item in catalog {
        let union_cnt = prob_invs.union(&item.invariants).count();
        let shared: Vec<String> = prob_invs.intersection(&item.invariants).cloned().collect();
        let score = if union_cnt == 0 {
            0.0
        } else {
            shared.len() as f64 / union_cnt as f64
        };
        if !shared.is_empty() {
            scored.push((score, item.domain, item.name, shared, item.mechanism));
        }
    }

    scored.sort_by(|a, b| {
        b.0.partial_cmp(&a.0)
            .unwrap_or(Ordering::Equal)
            .then_with(|| a.1.cmp(&b.1))
            .then_with(|| a.2.cmp(&b.2))
    });

    let matches_json: Vec<JsonValue> = scored
        .iter()
        .map(|(score, dom, name, shared, mech)| {
            obj(vec![
                ("domain", JsonValue::Str(dom.clone())),
                ("name", JsonValue::Str(name.clone())),
                ("isomorphism_score", JsonValue::Float(round4(*score))),
                (
                    "shared_invariants",
                    JsonValue::Array(shared.iter().map(|s| JsonValue::Str(s.clone())).collect()),
                ),
                ("mechanism", JsonValue::Str(mech.clone())),
            ])
        })
        .collect();

    let top_match = matches_json.first().cloned().unwrap_or(JsonValue::Null);

    obj(vec![
        (
            "problem_invariant_count",
            JsonValue::Int(prob_invs.len() as i64),
        ),
        ("match_count", JsonValue::Int(matches_json.len() as i64)),
        ("top_match", top_match),
        ("matches", JsonValue::Array(matches_json)),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

const FILLER_CLICHES: &[&str] = &[
    "in order to",
    "it is important to note",
    "at the end of the day",
    "needless to say",
    "as a matter of fact",
    "moving forward",
    "all things considered",
    "it goes without saying",
];

fn tokenize_words(text: &str) -> Vec<String> {
    let mut tokens = Vec::new();
    let mut cur = String::new();
    for ch in text.chars() {
        if ch.is_alphanumeric() {
            for lc in ch.to_lowercase() {
                cur.push(lc);
            }
        } else if !cur.is_empty() {
            tokens.push(std::mem::take(&mut cur));
        }
    }
    if !cur.is_empty() {
        tokens.push(cur);
    }
    tokens
}

fn split_sentences_preserve(text: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut cur = String::new();
    for ch in text.chars() {
        cur.push(ch);
        if ch == '.' || ch == '!' || ch == '?' {
            let trimmed = cur.trim();
            if !trimmed.is_empty() {
                out.push(trimmed.to_string());
            }
            cur.clear();
        }
    }
    let trimmed = cur.trim();
    if !trimmed.is_empty() {
        out.push(trimmed.to_string());
    }
    out
}

pub fn apply_gracian_razor(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let text = payload
        .get("text")
        .and_then(JsonValue::as_str)
        .unwrap_or("");
    let min_density = payload
        .get("min_density")
        .and_then(JsonValue::as_f64)
        .unwrap_or(0.65)
        .clamp(0.0, 1.0);

    let sentences = split_sentences_preserve(text);
    let mut kept: Vec<String> = Vec::new();
    let mut stripped: Vec<JsonValue> = Vec::new();
    let mut sum_density = 0.0;

    for sent in &sentences {
        let lower = sent.to_lowercase();
        let tokens = tokenize_words(sent);
        let unique: BTreeSet<String> = tokens.iter().cloned().collect();
        let lexical_diversity = if tokens.is_empty() {
            0.0
        } else {
            unique.len() as f64 / tokens.len() as f64
        };
        let filler_hits = FILLER_CLICHES
            .iter()
            .filter(|c| lower.contains(*c))
            .count();
        let penalty = filler_hits as f64 * 0.35;
        let density = (lexical_diversity - penalty).clamp(0.0, 1.0);
        sum_density += density;

        if density >= min_density && !tokens.is_empty() {
            kept.push(sent.clone());
        } else {
            stripped.push(JsonValue::Str(sent.clone()));
        }
    }

    let orig_count = sentences.len();
    let kept_count = kept.len();
    let stripped_count = stripped.len();
    let compression_ratio = if orig_count == 0 {
        0.0
    } else {
        stripped_count as f64 / orig_count as f64
    };
    let mean_density = if orig_count == 0 {
        0.0
    } else {
        sum_density / orig_count as f64
    };

    obj(vec![
        ("original_sentence_count", JsonValue::Int(orig_count as i64)),
        ("kept_sentence_count", JsonValue::Int(kept_count as i64)),
        (
            "stripped_sentence_count",
            JsonValue::Int(stripped_count as i64),
        ),
        (
            "compression_ratio",
            JsonValue::Float(round4(compression_ratio)),
        ),
        ("mean_density", JsonValue::Float(round4(mean_density))),
        ("razor_text", JsonValue::Str(kept.join(" "))),
        ("stripped_sentences", JsonValue::Array(stripped)),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

pub fn extract_axioms_and_parables(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let text = payload
        .get("text")
        .and_then(JsonValue::as_str)
        .unwrap_or("");
    let mut axioms: Vec<JsonValue> = Vec::new();

    for raw_line in text.lines() {
        let trimmed = raw_line
            .trim()
            .trim_start_matches('-')
            .trim_start_matches('*')
            .trim();
        if trimmed.is_empty() {
            continue;
        }
        let lower = trimmed.to_lowercase();
        let mut cond_opt: Option<(String, String)> = None;

        if let Some(if_pos) = lower.find("if ") {
            let after_if = &trimmed[if_pos + 3..];
            let after_if_lower = &lower[if_pos + 3..];
            if let Some(then_pos) = after_if_lower.find(" then ") {
                let c = after_if[..then_pos].trim().trim_end_matches(',');
                let q = after_if[then_pos + 6..].trim().trim_end_matches('.');
                if !c.is_empty() && !q.is_empty() {
                    cond_opt = Some((c.to_string(), q.to_string()));
                }
            } else if let Some(arrow_pos) = after_if.find("->") {
                let c = after_if[..arrow_pos].trim().trim_end_matches(',');
                let q = after_if[arrow_pos + 2..].trim().trim_end_matches('.');
                if !c.is_empty() && !q.is_empty() {
                    cond_opt = Some((c.to_string(), q.to_string()));
                }
            }
        } else if let Some(when_pos) = lower.find("when ") {
            let after_when = &trimmed[when_pos + 5..];
            if let Some(comma_pos) = after_when.find(',') {
                let c = after_when[..comma_pos].trim();
                let q = after_when[comma_pos + 1..].trim().trim_end_matches('.');
                if !c.is_empty() && !q.is_empty() {
                    cond_opt = Some((c.to_string(), q.to_string()));
                }
            }
        }

        if let Some((cond, cons)) = cond_opt {
            let axiom_str = format!("IF {cond} THEN {cons}");
            axioms.push(obj(vec![
                ("condition", JsonValue::Str(cond)),
                ("consequence", JsonValue::Str(cons)),
                ("axiom", JsonValue::Str(axiom_str)),
                ("source_line", JsonValue::Str(trimmed.to_string())),
            ]));
        }
    }

    obj(vec![
        ("axiom_count", JsonValue::Int(axioms.len() as i64)),
        ("axioms", JsonValue::Array(axioms)),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(map) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = map.get("op").and_then(JsonValue::as_str) else {
        return err_response("Missing string field 'op'");
    };
    let empty_payload = BTreeMap::new();
    let payload = map
        .get("payload")
        .and_then(JsonValue::as_object)
        .unwrap_or(&empty_payload);

    match op {
        "ping" => ok_response(obj(vec![
            ("pong", JsonValue::Bool(true)),
            ("worker", JsonValue::Str("agudeza-worker".to_string())),
            ("forbid_unsafe", JsonValue::Bool(true)),
        ])),
        "collide_bisociation_frames" => ok_response(collide_bisociation_frames(payload)),
        "apply_gracian_razor" => ok_response(apply_gracian_razor(payload)),
        "extract_axioms_and_parables" => ok_response(extract_axioms_and_parables(payload)),
        other => err_response(&format!("Unknown op '{other}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::json::parse_json;

    #[test]
    fn test_ping() {
        let req = parse_json(r#"{"op":"ping","payload":{}}"#).unwrap();
        let resp = dispatch_request(&req);
        assert_eq!(resp.as_object().unwrap().get("ok"), Some(&JsonValue::Bool(true)));
    }

    #[test]
    fn test_collide_and_razor_and_axioms() {
        let col = parse_json(
            r#"{"op":"collide_bisociation_frames","payload":{"problem_invariants":["anomaly_detection","self_baseline","isolation"]}}"#,
        )
        .unwrap();
        let c_res = dispatch_request(&col).as_object().unwrap().get("result").unwrap().as_object().unwrap().clone();
        assert!(c_res.get("match_count").and_then(JsonValue::as_i64).unwrap_or(0) >= 1);

        let raz = parse_json(
            r#"{"op":"apply_gracian_razor","payload":{"text":"At the end of the day, it is important to note that things happen. Pure Rust prevents memory corruption."}}"#,
        )
        .unwrap();
        let r_res = dispatch_request(&raz).as_object().unwrap().get("result").unwrap().as_object().unwrap().clone();
        assert_eq!(r_res.get("kept_sentence_count"), Some(&JsonValue::Int(1)));
        assert_eq!(r_res.get("stripped_sentence_count"), Some(&JsonValue::Int(1)));

        let ax = parse_json(
            r#"{"op":"extract_axioms_and_parables","payload":{"text":"- If latency exceeds 200ms then shed non-critical load.\nWhen queue depth rises, apply backpressure."}}"#,
        )
        .unwrap();
        let a_res = dispatch_request(&ax).as_object().unwrap().get("result").unwrap().as_object().unwrap().clone();
        assert_eq!(a_res.get("axiom_count"), Some(&JsonValue::Int(2)));
    }
}
