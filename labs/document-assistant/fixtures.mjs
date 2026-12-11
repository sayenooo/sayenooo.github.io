export const sample=[
  {
    "name": "Battery research (synthetic)",
    "text": "Battery health forecasting compares one-cycle state of health predictions against a persistence baseline. Mean absolute error measures forecast error. Independent vehicle validation is a separate requirement."
  },
  {
    "name": "Data engineering (synthetic)",
    "text": "The ingestion pipeline verifies archive checksums before parsing telemetry. A failed checksum blocks processing and records the error in an audit journal."
  },
  {
    "name": "Backend design (synthetic)",
    "text": "The API uses JWT authentication and PostgreSQL row-level security. Event registration is transactional to prevent duplicate membership and capacity violations."
  },
  {
    "name": "IoT architecture (synthetic)",
    "text": "The MQTT broker receives virtual sensor messages. The inference service processes historical telemetry and produces evidence-based maintenance advisories."
  },
  {
    "name": "Aerospace analysis (synthetic)",
    "text": "HDBSCAN clusters aircraft trajectories using spherical Hausdorff distances. Geometric outliers require further operational investigation."
  },
  {
    "name": "Model selection (synthetic)",
    "text": "Gaussian mixture models use expectation maximization. BIC penalizes model complexity more strongly than AIC for this example."
  }
];
export const cases=[
  {
    "question": "Which baseline compares battery state of health forecasts?",
    "source": "Battery research (synthetic)"
  },
  {
    "question": "What verifies archive checksums?",
    "source": "Data engineering (synthetic)"
  },
  {
    "question": "How does transactional registration prevent duplicate membership?",
    "source": "Backend design (synthetic)"
  },
  {
    "question": "Which broker receives virtual sensor messages?",
    "source": "IoT architecture (synthetic)"
  },
  {
    "question": "Which algorithm clusters aircraft trajectories?",
    "source": "Aerospace analysis (synthetic)"
  },
  {
    "question": "What penalizes complexity more strongly than AIC?",
    "source": "Model selection (synthetic)"
  }
];
