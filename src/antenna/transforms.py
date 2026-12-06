import numpy as np

def com_to_apc(
    position_ecef: np.ndarray,
    velocity_ecef: np.ndarray,
    pco: np.ndarray,
) -> np.ndarray:
    """
    Convert satellite Center of Mass position to
    Antenna Phase Center position.

    Parameters
    ----------
    position_ecef : np.ndarray
        Satellite CoM coordinates [m].

    velocity_ecef : np.ndarray
        Satellite velocity [m/s].

    pco : np.ndarray
        Satellite antenna phase center offset [m]
        in satellite-fixed frame [X, Y, Z].

    Returns
    -------
    np.ndarray
        APC coordinates in ECEF [m].
    """

    k_hat = -position_ecef / np.linalg.norm(position_ecef)

    e_hat = np.cross(position_ecef, velocity_ecef)
    e_hat /= np.linalg.norm(e_hat)

    j_hat = np.cross(k_hat, e_hat)
    j_hat /= np.linalg.norm(j_hat)

    R = np.column_stack([
        j_hat,
        e_hat,
        k_hat,
    ])

    return position_ecef + R @ pco

def apc_to_com(
    position_ecef: np.ndarray,
    velocity_ecef: np.ndarray,
    pco: np.ndarray,
) -> np.ndarray:
    k_hat = -position_ecef / np.linalg.norm(position_ecef)

    e_hat = np.cross(position_ecef, velocity_ecef)
    e_hat /= np.linalg.norm(e_hat)

    j_hat = np.cross(k_hat, e_hat)
    j_hat /= np.linalg.norm(j_hat)

    R = np.column_stack([
        j_hat,
        e_hat,
        k_hat,
    ])

    return position_ecef - R @ pco