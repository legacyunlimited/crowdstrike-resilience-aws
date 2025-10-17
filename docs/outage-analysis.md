# Outage Analysis
In July 2024, a defective CrowdStrike Falcon update caused a global Windows crash.  
This section breaks down the root causes and explains how this AWS architecture isolates failure domains to prevent cascading effects.

## Key Failure Triggers
- Centralized agent update pushed globally
- No rollback or isolation mechanism
- Global dependency coupling (single-point risk)

## Architectural Countermeasures
- Immutable AMIs per environment
- Auto Scaling rollback logic
- Blast radius isolation by subnet + region

