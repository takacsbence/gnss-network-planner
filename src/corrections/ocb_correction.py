import numpy as np

def compute_orbit_correction(
    sat_pos,
    sat_vel,
    sat_corr,
):
    """
    Convert SPARTN radial, along-track and cross-track
    corrections into ECEF coordinate corrections.

    The SPARTN OCB message provides orbit corrections in
    the RAC reference frame. This function constructs the
    RAC unit vectors from the satellite position and
    velocity vectors and transforms the correction into
    the ECEF frame.

    Parameters
    ----------
    sat_pos : ndarray, shape (3,)
        Broadcast satellite position in ECEF [m].

    sat_vel : ndarray, shape (3,)
        Broadcast satellite velocity in ECEF [m/s].

    sat_corr : OCBSatelliteCorrection
        Decoded SPARTN orbit correction.

    Returns
    -------
    ndarray, shape (3,)
        Orbit correction vector in ECEF coordinates [m].

    References
    ----------
    R : radial direction.
    A : along-track direction.
    C : cross-track direction.
    """
    if not sat_corr.orbit_present:
        return np.zeros(3)

    er = sat_pos / np.linalg.norm(sat_pos)

    ec = np.cross(
        sat_pos,
        sat_vel,
    )
    ec /= np.linalg.norm(ec)

    ea = np.cross(
        er,
        ec,
    )

    return (
        sat_corr.radial_correction * er
        + sat_corr.along_correction * ea
        + sat_corr.cross_correction * ec
    )
