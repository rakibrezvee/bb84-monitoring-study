"""BB84 session simulator from the project notebook."""

import numpy as np


def binary_entropy_from_bits(bits):


    if len(bits) == 0:
        return 0.0

    p1 = np.mean(bits)
    p0 = 1.0 - p1

    entropy = 0.0

    for p in [p0, p1]:
        if p > 0:
            entropy -= p * np.log2(p)

    return float(entropy)


def simulate_bb84_session(
    n_bits=10_000,
    noise_rate=0.0,
    loss_rate=0.0,
    eve_rate=0.0,
    seed=20261004,
    n_blocks=20
):

    rng = np.random.default_rng(seed)

    # 1. ALICE
    alice_bits = rng.integers(
        0,
        2,
        size=n_bits
    )

    alice_bases = rng.integers(
        0,
        2,
        size=n_bits
    )

    transmitted_bits = alice_bits.copy()
    state_bases = alice_bases.copy()


    # 2. EVE INTERCEPT-RESEND

    eve_intercepts = (
        rng.random(n_bits) < eve_rate
    )

    eve_bases = rng.integers(
        0,
        2,
        size=n_bits
    )

    eve_wrong_basis = (
        eve_intercepts &
        (eve_bases != alice_bases)
    )

    eve_random_results = rng.integers(
        0,
        2,
        size=n_bits
    )

    transmitted_bits[eve_wrong_basis] = (
        eve_random_results[eve_wrong_basis]
    )

    state_bases[eve_intercepts] = (
        eve_bases[eve_intercepts]
    )

    # 3. CHANNEL LOSS

    detected = (
        rng.random(n_bits) >= loss_rate
    )


    # 4. CHANNEL NOISE

    noise_mask = (
        rng.random(n_bits) < noise_rate
    )

    noisy_bits = transmitted_bits.copy()

    noisy_bits[noise_mask] = (
        1 - noisy_bits[noise_mask]
    )

    # 5. BOB


    bob_bases = rng.integers(
        0,
        2,
        size=n_bits
    )

    bob_bits = noisy_bits.copy()

    bob_wrong_basis = (
        bob_bases != state_bases
    )

    bob_random_results = rng.integers(
        0,
        2,
        size=n_bits
    )

    bob_bits[bob_wrong_basis] = (
        bob_random_results[bob_wrong_basis]
    )


    # 6. BB84 SIFTING

    sift_mask = (
        detected &
        (alice_bases == bob_bases)
    )

    alice_sifted = alice_bits[sift_mask]
    bob_sifted = bob_bits[sift_mask]

    sifted_bases = alice_bases[sift_mask]


    # 7. OVERALL QKD METRICS


    detected_bits = int(
        np.sum(detected)
    )

    detection_rate = (
        detected_bits / n_bits
    )

    sifted_bits = len(alice_sifted)

    sifted_ratio = (
        sifted_bits / n_bits
    )

    if sifted_bits > 0:

        errors = int(
            np.sum(
                alice_sifted != bob_sifted
            )
        )

        qber = (
            errors / sifted_bits
        )

    else:

        errors = 0
        qber = 0.0

    # 8. BASIS-SPECIFIC QBER


    z_mask = (
        sifted_bases == 0
    )

    x_mask = (
        sifted_bases == 1
    )

    if np.sum(z_mask) > 0:

        qber_z = np.mean(
            alice_sifted[z_mask] !=
            bob_sifted[z_mask]
        )

    else:

        qber_z = 0.0

    if np.sum(x_mask) > 0:

        qber_x = np.mean(
            alice_sifted[x_mask] !=
            bob_sifted[x_mask]
        )

    else:

        qber_x = 0.0

    # 9. BLOCK-LEVEL TEMPORAL STATISTICS

    block_indices = np.array_split(
        np.arange(n_bits),
        n_blocks
    )

    block_qbers = []
    block_detection_rates = []

    for indices in block_indices:

        block_detected = detected[indices]

        block_detection_rate = np.mean(
            block_detected
        )

        block_detection_rates.append(
            block_detection_rate
        )

        block_sift_mask = (
            detected[indices] &
            (
                alice_bases[indices] ==
                bob_bases[indices]
            )
        )

        block_alice = (
            alice_bits[indices][block_sift_mask]
        )

        block_bob = (
            bob_bits[indices][block_sift_mask]
        )

        if len(block_alice) > 0:

            block_qber = np.mean(
                block_alice != block_bob
            )

            block_qbers.append(
                block_qber
            )

    qber_block_std = (
        float(np.std(block_qbers))
        if len(block_qbers) > 0
        else 0.0
    )

    detection_block_std = (
        float(np.std(block_detection_rates))
    )

    # 10. SIFTED-KEY ENTROPY


    sifted_entropy = (
        binary_entropy_from_bits(
            bob_sifted
        )
    )

    # RETURN SESSION TELEMETRY


    return {

        "qber": float(qber),

        "detection_rate": float(
            detection_rate
        ),

        "sifted_ratio": float(
            sifted_ratio
        ),

        "qber_z": float(
            qber_z
        ),

        "qber_x": float(
            qber_x
        ),

        "qber_block_std": float(
            qber_block_std
        ),

        "detection_block_std": float(
            detection_block_std
        ),

        "sifted_entropy": float(
            sifted_entropy
        ),

        # Diagnostic values
        "detected_bits": detected_bits,

        "sifted_bits": sifted_bits,

        "errors": errors
    }
