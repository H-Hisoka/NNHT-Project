function [results, fis] = scholarship_fuzzy(scores)
%SCHOLARSHIP_FUZZY Minh hoa muc de xuat hoc bong bang suy luan Mamdani.
% Can MATLAB R2018b tro len va Fuzzy Logic Toolbox.
% Moi hang cua scores gom [diem_hoc_tap, diem_ren_luyen], cung thang 0-10.
% Dau ra ScholarshipPercent la ty le hoc bong de xuat tren thang 0-100%.
% Vi du: scholarship_fuzzy() hoac scholarship_fuzzy([8.5 8; 6 7])
% Thang diem, ham thuoc va luat duoi day la gia dinh minh hoa.

    if nargin == 0
        scores = [3 4; 6 7; 8.5 8; 9.5 9];
    end
    validateattributes(scores, {'numeric'}, ...
        {'2d', 'ncols', 2, 'nonempty', 'real', 'finite', '>=', 0, '<=', 10}, ...
        mfilename, 'scores');
    scores = double(scores);

    fis = mamfis('Name', 'Scholarship', 'AndMethod', 'min', ...
        'OrMethod', 'max', 'ImplicationMethod', 'min', ...
        'AggregationMethod', 'max', 'DefuzzificationMethod', 'centroid');

    inputNames = {'Academic', 'Conduct'};
    for index = 1:numel(inputNames)
        name = inputNames{index};
        fis = addInput(fis, [0 10], 'Name', name);
        fis = addMF(fis, name, 'trapmf', [0 0 4 6], 'Name', 'Low');
        fis = addMF(fis, name, 'trimf', [4 6 8], 'Name', 'Medium');
        fis = addMF(fis, name, 'trapmf', [6 8 10 10], 'Name', 'High');
    end

    fis = addOutput(fis, [0 100], 'Name', 'ScholarshipPercent');
    fis = addMF(fis, 'ScholarshipPercent', 'trapmf', [0 0 15 35], 'Name', 'Low');
    fis = addMF(fis, 'ScholarshipPercent', 'trimf', [25 50 75], 'Name', 'Medium');
    fis = addMF(fis, 'ScholarshipPercent', 'trapmf', [65 85 100 100], 'Name', 'High');

    % Cot: hoc tap, ren luyen, hoc bong, trong so, phep noi (1 = AND).
    % Chi so ham thuoc: 1 = thap, 2 = trung binh, 3 = cao.
    rules = [
        1 1 1 1 1
        1 2 1 1 1
        1 3 1 1 1
        2 1 1 1 1
        2 2 2 1 1
        2 3 2 1 1
        3 1 2 1 1
        3 2 2 1 1
        3 3 3 1 1
    ];
    fis = addRule(fis, rules);

    percentages = evalfis(fis, scores);
    results = array2table([scores, percentages], ...
        'VariableNames', {'Academic', 'Conduct', 'ScholarshipPercent'});

    if nargout == 0
        disp(results);
    end
end
