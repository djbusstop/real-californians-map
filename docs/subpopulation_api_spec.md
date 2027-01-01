# Subpopulation API

The scoring service (`data-pipeline/server.py`) gives access to the Complex People Population Model. It takes a subpopulation definition and returns how many of its members are estimated to live in each California census tract. The method is in [METHODOLOGY.md](../METHODOLOGY.md).

## 1. Endpoints

| Endpoint | Purpose |
|---|---|
| `POST /score` | Score one subpopulation |
| `GET /health` | Returns `{"status": "ok", "pums_records": 1853429}` once the service is ready |

Requests are accepted from any origin, without authentication.

## 2. Request

### 2.1 Example

```json
{
  "name": "Bus driver",
  "vibe": "drives the bus. takes the bus home.",
  "threshold": 0.5,
  "required": [
    { "field": "AGEP", "op": "range", "value": [22, 65] },
    { "field": "OCCP", "op": "occupation_soc_major", "value": [53] },
    { "field": "WKHP", "op": "gte", "value": 30 }
  ],
  "optional": [
    { "field": "TEN", "answers": [{ "op": "eq", "value": 3, "weight": 1.5 }] },
    { "field": "VEH", "answers": [
      { "op": "eq", "value": 0, "weight": 2 },
      { "op": "eq", "value": 1, "weight": 1 }
    ] },
    { "field": "JWTRNS", "answers": [
      { "op": "in", "value": [2, 3, 4, 5, 6], "weight": 0.5 }
    ] }
  ],
  "proxy_gap": "The occupation group is all of transportation and material moving, not only bus drivers."
}
```

### 2.2 Body

| Key | Type | Required | Meaning |
|---|---|---|---|
| `name` | string | yes | Display name |
| `vibe` | string | yes | Short description |
| `required` | list of conditions or `any` groups | yes | Who is eligible. At least one |
| `optional` | list of traits | no | What earns points. Without any, everyone eligible is a member |
| `threshold` | number | no | Share of the available points a member must earn, above 0 and up to 1. Default 0.5 |
| `proxy_gap` | string | no | What the census cannot show about the subpopulation |

Only `required`, `optional` and `threshold` affect the result. Other keys are ignored.

### 2.3 How a person is scored

A person is **eligible** if they meet every entry in `required`. For each trait in `optional`, they earn the weight of their best matching answer, or nothing. Their **fit** is the points earned divided by the sum of each trait's highest weight. An eligible person whose fit is at least `threshold` is a **member**. The sources for this rule are in METHODOLOGY.md, "Scoring".

### 2.4 Conditions and traits

A **condition** has a `field`, an `op` and a `value`:

```json
{ "field": "AGEP", "op": "range", "value": [25, 65] }
```

An entry in `required` is a condition, or `any` with a list of conditions, which is met when at least one of them is:

```json
"required": [
  { "field": "AGEP", "op": "range", "value": [30, 40] },
  { "any": [
    { "field": "RACBLK", "op": "eq", "value": 1 },
    { "field": "RACASN", "op": "eq", "value": 1 }
  ] }
]
```

This means aged 30 to 40, and Black or Asian. The conditions in `any` can be about different fields. An `any` cannot contain another, and every mix of AND and OR can be written without doing so (METHODOLOGY.md, "Sources for the rule").

A **trait** has a `field` and one or more `answers`, each with an `op`, a `value` and a positive `weight`:

```json
{ "field": "TEN", "answers": [
  { "op": "in", "value": [1, 2], "weight": 2 },
  { "op": "eq", "value": 3, "weight": 0.5 }
] }
```

Each field can appear in only one trait. It can also appear in `required`. The fields are listed in [fields.md](fields.md).

| `op` | `value` | Matches when the field |
|---|---|---|
| `eq` | a value | equals it |
| `in` | list of values | is one of them |
| `range` | `[low, high]` | is between them, both included |
| `gte` | number | is at least that |
| `lte` | number | is at most that |
| `occupation_soc_major` | list of SOC major groups | is an occupation in one of them (`OCCP`) |
| `industry_naics` | list of NAICS sectors | is an industry in one of them (`INDP`) |

A blank field matches nothing. The occupation groups and industry sectors are listed in [fields.md](fields.md#work-and-commuting). NAICS sectors 31–33, 44–45 and 48–49 go by 31, 44 and 48.

### 2.5 The subpopulation ID

The ID is the first 12 characters of the SHA-256 hash of `threshold`, `required` and `optional`. These differences do not change it:

- the order of entries in `required`, conditions within `any`, traits, or answers within a trait
- the order of values, or repeated values, in `in`, `occupation_soc_major` and `industry_naics`
- weights that are equal to two decimals, and thresholds that are equal to four
- leaving out `threshold` instead of giving 0.5, or `optional` instead of an empty list

## 3. Response

### 3.1 Example

```json
{
  "id": "8f0841811cfe",
  "name": "Bus driver",
  "tract_scores": {
    "06001420100": { "8f0841811cfe": 4.6 },
    "06001420200": { "8f0841811cfe": 7.5 }
  },
  "stats": {
    "weighted_member_count": 185904,
    "weighted_gate_pass": 1160959,
    "weighted_soft_total": 283658,
    "mean_fit_per_member": 0.6571,
    "concentration_index": 0.399,
    "n_pumas_nonzero": 281,
    "n_pumas_total": 281
  }
}
```

### 3.2 Keys

| Key | Meaning |
|---|---|
| `id` | The subpopulation ID (section 2.5) |
| `name` | The name sent the first time this definition was scored |
| `tract_scores` | Estimated members in each tract, to one decimal, by 11-digit tract code and subpopulation ID. Tracts that round to zero are left out |
| `stats` | Summary figures |

### 3.3 Summary figures

Every figure counts people using the survey's person weights (`PWGTP`).

| Key | Meaning |
|---|---|
| `weighted_member_count` | Members |
| `weighted_gate_pass` | Eligible people |
| `weighted_soft_total` | The fit scores of eligible people, added up |
| `mean_fit_per_member` | Average fit of members, from 0 to 1 |
| `concentration_index` | Gini coefficient of the members in each PUMA (Gini 1912): 0 when every PUMA has the same number, close to 1 when one PUMA has them all |
| `n_pumas_nonzero` | PUMAs with at least one member |
| `n_pumas_total` | PUMAs in California, 281 |

With PUMA counts `x_1 ≤ … ≤ x_n`, the Gini coefficient is

```
G = 2 · Σ_i (i · x_i) / (n · Σ_i x_i) − (n + 1) / n
```

A subpopulation with no members returns zero for every figure except `n_pumas_total`, and no tracts.

## 4. Errors

An invalid definition returns HTTP 422:

```json
{
  "error": "validation_error",
  "code": "unknown_field",
  "message": "Field 'AGPE' is not in the known PUMS fields list.",
  "field_path": "required[0].field"
}
```

Only the first problem is reported.

| `code` | Cause |
|---|---|
| `no_required_gate` | `required` is missing or empty |
| `unknown_field` | A field is not loaded |
| `unknown_op` | An operator is not in the table above |
| `bad_value_shape` | The value is not a list of supported occupation groups or industry sectors |
| `repeated_field` | A field is in more than one trait |
| `bad_threshold` | The threshold is not above 0 and up to 1 |
| `validation_error` | Anything else, such as a missing or non-positive weight, or an empty `any` |

The values given to the other operators are not checked. A failure while scoring returns HTTP 500.

## 5. Saved results

Each response is saved as `data-pipeline/cache/subpopulations/response_<id>.json`, about 350 KB, and returned the next time the same definition is sent. Results are not cleared automatically: delete the folder after changing the data, the code or a file in `config/`.

## Reference

- Gini, C. (1912). *Variabilità e mutabilità*. Bologna: C. Cuppini.
