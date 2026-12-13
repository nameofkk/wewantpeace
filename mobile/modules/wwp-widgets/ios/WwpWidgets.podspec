Pod::Spec.new do |s|
  s.name           = 'WwpWidgets'
  s.version        = '1.0.0'
  s.summary        = 'WeWantPeace home screen widgets and Live Activities bridge'
  s.description    = 'Stores widget settings in the App Group, reloads WidgetKit timelines and manages Live Activity push tokens.'
  s.author         = 'WeWantPeace'
  s.homepage       = 'https://www.wewantpeace.live'
  s.license        = { :type => 'UNLICENSED' }
  s.platforms      = { :ios => '15.1' }
  s.source         = { :git => '' }
  s.static_framework = true
  s.swift_version  = '5.9'

  s.dependency 'ExpoModulesCore'
  s.frameworks = 'WidgetKit'
  s.weak_frameworks = 'ActivityKit'

  s.pod_target_xcconfig = {
    'DEFINES_MODULE' => 'YES',
  }

  s.source_files = '**/*.{h,m,swift}'
end
