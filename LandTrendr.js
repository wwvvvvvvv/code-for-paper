// 定义影像集参数
var startYear = 2020;
var endYear = 2023;
var startDay = '01-01';
var endDay = '07-15';

var index = 'NBR';
var maskThese = ['cloud', 'shadow', 'snow', 'water'];

// 定义landtrendr参数
var runParams = { 
  maxSegments:            6,
  spikeThreshold:         0.9,
  vertexCountOvershoot:   3,
  preventOneYearRecovery: true,
  recoveryThreshold:      0.25,
  pvalThreshold:          0.05,
  bestModelProportion:    0.75,
  minObservationsNeeded:  6
};

// 定义变化参数
var changeParams = {
  delta:  'loss',
  sort:   'greatest',
  year:   {checked:true, start:2020, end:2023},
  mag:    {checked:true, value:200,  operator:'>'},
  dur:    {checked:true, value:4,    operator:'<'},
  preval: {checked:true, value:300,  operator:'>'},
  mmu:    {checked:true, value:11},
  
};


//各项参数设置好了，就可以开始运行LandTrendr了！

// 加载API
var ltgee = require('users/emaprlab/public:Modules/LandTrendr.js'); 

// add index to changeParams object
changeParams.index = index;

// 运行landtrendr
var lt = ltgee.runLT(startYear, endYear, startDay, endDay, ROI, index, [], runParams, maskThese);

// 得到 change map layers
var changeImg = ltgee.getChangeMap(lt, changeParams);

// 可视化字典
var palette = ['#9400D3', '#4B0082', '#0000FF', '#00FF00', '#FFFF00', '#FF7F00', '#FF0000'];
var yodVizParms = {
  min: startYear,
  max: endYear,
  palette: palette
};

// 可视化参数
var magVizParms = {
  min: 200,
  max: 800,
  palette: palette
};

// 将扰动图可视化
Map.centerObject(ROI,11);
Map.addLayer(changeImg.select(['mag']), magVizParms, 'Magnitude of Change');
Map.addLayer(changeImg.select(['yod']), yodVizParms, 'Year of Detection');

//设置显示样式：color代表边界颜色；fillcolor代表填充颜色
var styling={color:'red',fillColor:'00000000'}
//JX就是矢量边界
// Map.addLayer(ROI.style(styling),{},"zp")

// 将结果下载到谷歌云盘

var exportImg = changeImg.clip(ROI).unmask(0).short();
Export.image.toDrive({
      image: exportImg,        
      description: 'fj_grNBR_20-23', 
      region: ROI ,
      scale: 30, 
      maxPixels: 1e13
});
