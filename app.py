#!/usr/bin/env python3
# app.py
# Updated BB84 Visual Simulator with English input and Quantum Circuit visualization.

import streamlit as st
import numpy as np
import plotly.graph_objects as go
import json
from typing import Optional, List
import backend
from qiskit.visualization import circuit_drawer
from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer

# Optional PNG export for circuit diagrams
try:
    import kaleido  # noqa: F401
    HAS_KALEIDO = True
except Exception:
    HAS_KALEIDO = False

# -------------------------
# Page setup & CSS
# -------------------------
st.set_page_config(page_title="BB84 Visual Simulator", layout="wide")
st.markdown(
    """
    <style>
     body { background: #0b1220; color: #e5e7eb; }
     .pill {display:inline-block; padding:4px 10px; border-radius:999px; background:#111827; color:#e5e7eb; margin-right:6px; font-size:12px}
     .keychip {display:inline-block; padding:6px 10px; border-radius:10px; margin:4px; background:#0b1220; color:#e2e8f0; border:1px solid #172039}
     .inspect {background:#0b1220; border:1px solid #172039; border-radius:12px; padding:10px;}
     .small {font-size:12px; color:#b6c2d9}
     hr {border-color:#172039}
    </style>
    """,
    unsafe_allow_html=True
)

st.title("BB84 Quantum Key Distribution — Visual Simulator")
st.caption("Visualizing secure communication via quantum principles.")

# -------------------------
# Sidebar controls
# -------------------------
st.sidebar.header("Simulation Controls")

# Input selection for binary or English
input_mode = st.sidebar.radio("Input Type", ["Random bits (default)", "Binary", "English"])

user_input = ""
user_bases_input = ""
bob_bases_input = ""

if input_mode == "Random bits (default)":
    n_qubits = st.sidebar.slider("Number of Qubits", 8, 128, 32, step=1)
    
elif input_mode == "Binary":
    user_input = st.sidebar.text_input("Alice's Binary String (e.g., 010110)", value="")
    n_qubits = len(user_input) if user_input else 0
    if n_qubits == 0:
        st.sidebar.warning("Please enter a binary string.")
    
elif input_mode == "English":
    user_input = st.sidebar.text_area("Alice's English Message", value="Hello BB84!")
    # Convert English to binary ASCII
    if user_input:
        user_input_binary = ''.join(format(ord(char), '08b') for char in user_input)
        n_qubits = len(user_input_binary)
    else:
        n_qubits = 0
        st.sidebar.warning("Please enter a message.")

st.sidebar.markdown("---")

# Basis selection for Alice
basis_mode = st.sidebar.radio("Alice's Basis Selection", ["Random (Standard BB84)", "Manual (Z/X)"])
if basis_mode == "Manual (Z/X)":
    user_bases_input = st.sidebar.text_input("Alice's Bases (0=Z, 1=X)", value="")
    if len(user_bases_input) != n_qubits:
        st.sidebar.warning(f"Bases length ({len(user_bases_input)}) must match qubit count ({n_qubits}).")

st.sidebar.markdown("---")
eve_prob = st.sidebar.slider("Eve Intercept Probability", 0.0, 1.0, 0.25, step=0.01)
add_noise = st.sidebar.checkbox("Add channel/device noise", value=True)
seed = st.sidebar.number_input("Random Seed", value=42, step=1)
run_clicked = st.sidebar.button("▶ Run Simulation", use_container_width=True)

# ---- NEW: Bob's basis selection ----
bob_basis_mode = st.sidebar.radio("Bob's Basis Selection", ["Random (Standard BB84)", "Manual (Z/X)"])
if bob_basis_mode == "Manual (Z/X)":
    bob_bases_input = st.sidebar.text_input("Bob's Bases (0=Z, 1=X)", value="")
    if len(bob_bases_input) != n_qubits:
        st.sidebar.warning(f"Bob's bases length ({len(bob_bases_input)}) must match qubit count ({n_qubits}).")

# -------------------------
# Helpers & visual settings
# -------------------------
BIT_COLOR = {0: "#60a5fa", 1: "#fb923c"}  # blue / orange
BASIS_SYMBOL = {0: "+", 1: "×"} # Z / X
def parse_bases_str(s: str, expected_len: Optional[int] = None) -> Optional[List[int]]:
    if not s: return None
    mapping = {"0":0,"1":1,"z":0,"Z":0,"+":0,"x":1,"X":1,"×":1,"*":1}
    out = []
    for ch in s:
        if ch not in mapping: return None
        out.append(mapping[ch])
    if expected_len is not None and len(out) != expected_len:
        return None
    return out

def get_circ(bit, basis, eve_intercept=False):
    """Generates a Qiskit circuit for visualization."""
    qc = QuantumCircuit(1, 1)
    # Alice's preparation
    if bit == 1: qc.x(0)
    if basis == 1: qc.h(0)
    qc.barrier()
    
    # Eve's action
    if eve_intercept:
        qc.z(0) # Simple visual cue for Eve's presence
        qc.barrier()
    
    # Bob's measurement
    # NOTE: In a real simulation, Bob would apply H gate if his basis is X
    # but here we visualize the state as it arrives.
    # We can add an 'E-B' line to show Eve's effect on Bob.
    
    return qc
    
# -------------------------
# Run simulation
# -------------------------
if run_clicked and n_qubits > 0:
    st.markdown("---")
    
    # Prepare inputs for the backend
    if input_mode == "Random bits (default)":
        np.random.seed(seed)
        alice_bits = list(np.random.randint(2, size=n_qubits))
    elif input_mode == "Binary":
        alice_bits = [int(c) for c in user_input]
    elif input_mode == "English":
        alice_bits = [int(c) for c in user_input_binary]

    if basis_mode == "Random (Standard BB84)":
        np.random.seed(seed)
        alice_bases = list(np.random.randint(2, size=n_qubits))
    else: # Manual basis
        alice_bases = parse_bases_str(user_bases_input, n_qubits)
        if alice_bases is None:
            st.error("Invalid bases input.")
            st.stop()
    
    if bob_basis_mode == "Random (Standard BB84)":
        np.random.seed(seed + 1)
        bob_bases = list(np.random.randint(2, size=n_qubits))
    else:  # Manual
        bob_bases = parse_bases_str(bob_bases_input, n_qubits)
        if bob_bases is None:
            st.error("Invalid Bob bases input.")
            st.stop()

    with st.spinner("Running BB84 backend..."):
            result = backend.run_bb84(
                n_qubits=n_qubits,
                alice_bits=alice_bits,
                alice_bases=alice_bases,
                bob_bases=bob_bases,
                eve_prob=eve_prob,
                noise=add_noise,
                seed=seed
            )

    # Display results
    st.markdown("### Simulation Results")
    st.info("The simulation shows the exchange of a quantum state for each qubit. Look for a low QBER to ensure the key is secure.")
    
    # Qubit by Qubit visualization
    vis_container = st.container()
    
    # Quantum Circuit and animation
    for i in range(n_qubits):
        col1, col2 = st.columns([1, 2])
        
        # Display quantum circuit
        with col1:
            st.markdown(f"#### Qubit {i+1}")
            bit = result["alice_bits_raw"][i]
            alice_basis = result["alice_bases"][i]
            bob_basis = result["bob_bases"][i]
            eve_intercepted = i in result["eve_intercepted_indices"]

            qc = QuantumCircuit(1, 1)
            # Alice's preparation
            if bit == 1: qc.x(0)
            if alice_basis == 1: qc.h(0)
            qc.barrier()

            # Optional: Eve's action
            if eve_intercepted:
                # Add a visual representation of Eve's measurement
                if bob_basis == 1: qc.h(0) # Eve measures in random basis
                qc.measure(0, 0)
                qc.barrier()

            # Bob's measurement
            if bob_basis == 1: qc.h(0)
            qc.measure(0, 0)
            
            st.text("Quantum Circuit Diagram:")
            from qiskit.qasm3 import dumps
            st.code(dumps(qc), language='qiskit')
             # Using qiskit's built-in QASM for code display
            
            # Draw and display as image
            try:
                from qiskit.visualization import circuit_drawer
                import matplotlib.pyplot as plt
                import streamlit as st
                st.subheader("Quantum Circuit")
                fig = circuit_drawer(qc, output="mpl")  # Returns a Matplotlib Figure
                st.pyplot(fig)
            except Exception as e:
                st.warning(f"Could not render circuit: {e}")

        # Display protocol animation
        with col2:
            st.markdown("#### Real-Time Qubit Exchange")
            
            # This is where the real-time animation logic would go.
            # We can mock a simple animation for now using a loop.
            st.write(f"**Step 1: Alice Prepares**")
            st.write(f"Alice prepares bit `{bit}` in the `{BASIS_SYMBOL[alice_basis]}` basis.")
            
            st.write("**Step 2: Transmission (with potential Eve interception)**")
            if eve_intercepted:
                st.error("⚠️ **Eve Intercepted!** She measured the qubit and resends a new one to Bob.")
            else:
                st.success("✅ **Secure Transmission.** The qubit travels uninterrupted.")
            
            st.write("**Step 3: Bob Measures**")
            st.write(f"Bob measures using his `{BASIS_SYMBOL[bob_basis]}` basis.")
            
            # Show the result of the individual qubit exchange
            if alice_bases[i] == bob_bases[i]:
                st.write("**Outcome: Basis Matched!** This bit is kept for the key.")
                if result["sifted_alice"][len(result["sifted_bob"]) - 1] != result["sifted_bob"][-1]:
                    st.warning("Bit Mismatch! This is an error.")
                else:
                    st.success("Bits match.")
            else:
                st.write("**Outcome: Bases Mismatched.** This bit is discarded.")

    st.markdown("---")

    # Final Metrics and Key Display
    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("Final Sifted Keys")
        sifted_len = len(result["sifted_alice"])
        st.write(f"Sifted Key Length: {sifted_len}")
        st.write(f"Sifted QBER: {result['qber_sifted']:.2%}")
        
        st.write("**Alice's Sifted Key:**")
        st.markdown("".join([f"<span class='keychip'>{b}</span>" for b in result["sifted_alice"]]), unsafe_allow_html=True)
        
        st.write("**Bob's Sifted Key:**")
        st.markdown("".join([f"<span class='keychip'>{b}</span>" for b in result["sifted_bob"]]), unsafe_allow_html=True)
        
    with col2:
        st.subheader("Key Exchange Summary")
        st.metric("Total Qubits", n_qubits)
        st.metric("Eve Intercepted", len(result["eve_intercepted_indices"]))
        
        if result['qber_sifted'] > 0.11:
            st.warning("⚠️ **High QBER.** The channel is likely insecure due to eavesdropping or high noise.")
        else:
            st.success("✅ **Low QBER.** The key is likely secure.")
            
    st.markdown("---")
    
else:
    st.info("Adjust parameters on the left and click 'Run Simulation'.")