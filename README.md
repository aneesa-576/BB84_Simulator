# BB84 Simulator (QKD-Simulator for BB84 protocol)

A **Minimum Viable Product (MVP)** web-based simulator for **Quantum Key Distribution (QKD)** using the **BB84 protocol**.  
This project is designed primarily as a **learning tool** to help students, researchers, and enthusiasts **understand the BB84 protocol** and **simulate its working** with real-time visualizations.

---

## 🚀 Features
- **Frontend (Streamlit / React + Tailwind)**  
  - Clean UI for step-by-step visualization of BB84.  
  - Interactive simulation of qubit generation, transmission, and measurement.  
  - Toggle options to simulate **Eve’s eavesdropping**.  
  - Live error rate calculation and key reconciliation.  

- **Backend (Python + Flask)**  
  - Implements the **core BB84 protocol logic**.  
  - Random bit and basis generation (quantum-inspired).  
  - Secure key reconciliation and error detection.  
  - REST API endpoints to connect with the frontend.  

- **Visualization**  
  - Qubit state diagrams and error rate plots using `matplotlib` or `Plotly`.  
  - Helps in **visualizing quantum uncertainty and basis mismatch**.  

---

## 🛠️ Tech Stack
**Frontend:** Streamlit / React, TailwindCSS, Axios  
**Backend:** Python (Flask), NumPy, Matplotlib / Plotly  
**Other Tools:** Git, REST APIs, JSON  

---

## 📘 How It Works (BB84 Simulation)

1. **Alice generates random bits & bases**  
   - A random sequence of bits (0s and 1s) and bases (+ or ×) is created.  
   - Qubits are prepared based on this sequence.  

2. **Bob measures the qubits**  
   - Bob randomly chooses bases to measure the incoming qubits.  
   - Measurement outcomes depend on whether his basis matches Alice’s.  

3. **Basis reconciliation**  
   - Alice and Bob publicly compare their chosen bases.  
   - Bits measured in matching bases are kept as the **raw key**, while others are discarded.  

4. **Eavesdropping detection**  
   - If **Eve** (an eavesdropper) tries to intercept, she introduces errors due to quantum measurement disturbance.  
   - By checking a subset of bits, Alice and Bob estimate the **error rate**.  

5. **Key sifting & finalization**  
   - After discarding mismatched and error-prone bits, Alice and Bob are left with a **shared secret key**.  
   - Error correction and privacy amplification can be applied for extra security.  

---

## 🧩 Future Improvements

- Support for **multi-user collaboration** in experiments.  
- Integration with **IBM Quantum backends** via Qiskit for real quantum hardware execution.  
- More advanced **error correction and privacy amplification** techniques.  
- **Cloud deployment** (AWS, Azure, GCP) for scalability.  
- Enhanced **UI/UX with real-time interactive visualizations**.  
- **Gamified learning mode** for students to practice QKD concepts.  

---

## 🙌 Acknowledgements

This project was built as part of a learning initiative to make **Quantum Key Distribution (QKD)** easier to understand for students, developers, and enthusiasts.  

- Thanks to the **IBM Qiskit community** for providing open-source tools and simulators.  
- Inspiration drawn from **academic research on BB84** and quantum cryptography.  
- Gratitude to our mentors, peers, and everyone who tested this MVP.  
