# Architecture and algorithms

The historical implementation remains in TWWRF/Process.py without modification. The modern package separates coordinate mapping, array application, regional lookup and file I/O.

For each rectilinear source axis, sort coordinates once and locate adjacent indices by binary search. Select the nearest coordinate independently on each axis; this minimizes squared Euclidean distance in coordinate degrees. Ties select the larger coordinate. No geographic longitude wrap or spherical distance is modeled.

Mapping construction costs O(L log L + M log M + P(log L + log M)) for axis lengths L and M and P target cells. Applying the mapping costs O(TP) for T leading slices. The historical code repeats coordinate searches for every time slice. Exact boundary coordinates now work; out-of-domain targets fail explicitly. Regional masks are boolean arrays keyed by numeric IDs, rather than hard-coded named attributes.

The NetCDF adapter loads arrays into memory; lazy distributed execution is outside scope. Synthetic tests compare against a brute-force reference, not every historical research output.
