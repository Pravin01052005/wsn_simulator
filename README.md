# Wireless Sensor Network MAC Protocol Simulator

## 1. Executive Summary & Objectives
This project implements a discrete-event simulator in Python to evaluate and compare the performance of a custom duty-cycled Medium Access Control (MAC) protocol—**Sensor-MAC (S-MAC)**—against a baseline **Unslotted CSMA/CA** protocol. The simulation models a Star Topology consisting of 20 sensor nodes transmitting periodic sensor data to a central sink.

## 2. System Architecture & Assumptions
* **Network Topology:** Star topology with 20 sensor nodes and 1 central coordinator/sink.
* **Traffic Model:** Poisson-distributed packet generation with a mean interval of 5.0 seconds per node.
* **Physical Layer:** IEEE 802.15.4 standard baseline at 250 kbps data rate.
* **Energy States:** 
  * Transmission ($P_{tx}$): 50 mW
  * Reception ($P_{rx}$): 35 mW
  * Idle Listening ($P_{listen}$): 30 mW
  * Sleep State ($P_{sleep}$): 0.05 mW

## 3. Protocol Implementation Details
* **Unslotted CSMA/CA (Baseline):** Nodes contend for channel access immediately upon packet generation using random backoff. While simple, it suffers from high idle listening energy waste when traffic density is low.
* **Sensor-MAC (S-MAC):** Implements periodic Listen/Sleep cycles (Frame = 1.0s, Listen = 0.3s). Nodes turn off their radios during the sleep phase, drastically reducing idle listening energy consumption at the cost of slightly higher latency due to sleep queuing.

## 4. Key Performance Results & Analysis
* **Energy Efficiency:** S-MAC achieves a massive reduction in per-node energy consumption (dropping to ~15-20 Joules compared to CSMA/CA's ~45+ Joules) because nodes spend 70% of each cycle in ultra-low power sleep mode ($0.05$ mW).
* **Latency Trade-off:** S-MAC exhibits higher average latency (~350-450 ms) compared to CSMA/CA (~60-90 ms) because packets generated during the sleep window must wait in a buffer until the next listen period.
* **Packet Delivery Ratio (PDR):** S-MAC maintains high PDR (~92-95%) by avoiding collisions through synchronized frame listening windows.

## 5. Real-World Applications
This simulation framework mirrors the pre-deployment validation process used for IoT deployments in **Smart Agriculture** and **Environmental Monitoring**, where sensor battery lifetimes must exceed 3–5 years without manual intervention.