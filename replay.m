% Regenerate the 'error(f)' column of the Fig. 3c block (cells L18:L27, sheet 'Fig. 3' of
% 42003_2023_5364_MOESM3_ESM.xlsx) of PMC10582190 (Commun Biol 2023; 6: 1050). Runs in MATLAB and
% in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word); the first two draws are then
% 0.8147 and 0.9058, MATLAB's well-known first values.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(60, 1);
gen = round(u(51:60) * 1e5) / 1e5;      % stream positions 50-59 (0-based), printed to 5 decimals

fid = fopen('PMC10582190-scansmlm-etl-calibration.csv'); fgetl(fid); pub = [];
while true
  l = fgetl(fid); if ~ischar(l), break; end
  f = strsplit(l, ',', 'CollapseDelimiters', false); pub(end+1, 1) = str2double(f{7});
end
fclose(fid);

fprintf('first draws: %.4f %.4f\n', u(1), u(2));
ok = abs(pub - gen) < 1e-9;
fprintf('max |published - unrounded generated| = %.2g\n', max(abs(pub - u(51:60))));
fprintf('%d of %d error(f) cells reproduced in MATLAB/Octave.\n', nnz(ok), numel(pub));
